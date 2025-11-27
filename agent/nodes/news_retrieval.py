"""Node for retrieving trending coffee industry intelligence"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from agent.utils.web_scraper import parse_rss_feed

TOPIC_WEIGHTS = {
    "price": 1.0,
    "climate": 0.95,
    "brewing": 0.65,
    "innovation": 0.7,
    "community": 0.55,
    "general": 0.6,
}

SOURCE_BONUS = {
    "community": 0.08,  # social chatter can spike trends
    "price": 0.05,
    "climate": 0.05,
}

SOURCE_CONFIGS: List[Dict[str, Any]] = [
    {
        "name": "Google News – Coffee Price Watch",
        "url": "https://news.google.com/rss/search?q=coffee+price+market&hl=en-US&gl=US&ceid=US:en",
        "topic": "price",
    },
    {
        "name": "Google News – Climate & Coffee",
        "url": "https://news.google.com/rss/search?q=coffee+climate+impact&hl=en-US&gl=US&ceid=US:en",
        "topic": "climate",
    },
    {
        "name": "Google News – Brewing Innovations",
        "url": "https://news.google.com/rss/search?q=coffee+brewing+innovation&hl=en-US&gl=US&ceid=US:en",
        "topic": "brewing",
    },
    {
        "name": "Google News – Specialty Coffee Trends",
        "url": "https://news.google.com/rss/search?q=specialty+coffee+trend&hl=en-US&gl=US&ceid=US:en",
        "topic": "innovation",
    },
    {
        "name": "Reddit r/Coffee",
        "url": "https://www.reddit.com/r/Coffee/.rss",
        "topic": "community",
    },
    {
        "name": "Reddit r/Espresso",
        "url": "https://www.reddit.com/r/espresso/.rss",
        "topic": "community",
    },
    {
        "name": "Google News – Coffee Supply Chain",
        "url": "https://news.google.com/rss/search?q=coffee+supply+chain&hl=en-US&gl=US&ceid=US:en",
        "topic": "general",
    },
]

INTEL_REFERENCES = [
    {
        "name": "International Coffee Organization (ICO)",
        "url": "https://www.ico.org/",
        "focus": "Global prices, production stats, trade data (daily/monthly/annual, free)",
    },
    {
        "name": "World Bank Commodity Prices",
        "url": "https://www.worldbank.org/en/research/commodity-markets",
        "focus": "Historical coffee price data (monthly, free)",
    },
    {
        "name": "USDA Coffee: World Markets and Trade",
        "url": "https://www.fas.usda.gov/data/coffee-world-markets-and-trade",
        "focus": "Production, consumption, trade forecasts (semi-annual, free)",
    },
    {
        "name": "Investing.com Commodities",
        "url": "https://www.investing.com/commodities/coffee-historical-data",
        "focus": "Real-time & historical price data (daily, free with registration)",
    },
    {
        "name": "UN Comtrade Database",
        "url": "https://comtradeplus.un.org/",
        "focus": "Global trade statistics (regular updates, free basic access)",
    },
    {
        "name": "Reddit Coffee Community",
        "url": "https://www.reddit.com/r/coffee/",
        "focus": "Consumer sentiment, brewing trends (real-time, free)",
    },
    {
        "name": "Twitter/X Coffee Hashtags",
        "url": "https://twitter.com/search?q=%23coffeelover%20OR%20%23specialtycoffee%20OR%20%23baristalife",
        "focus": "Social sentiment, brewing innovations (real-time, free)",
    },
    {
        "name": "Specialty Coffee Association (SCA)",
        "url": "https://sca.coffee/",
        "focus": "Research, standards, brewing methods (regular publications, free resources)",
    },
    {
        "name": "Google Trends – Coffee",
        "url": "https://trends.google.com/trends/explore?q=coffee",
        "focus": "Search volume trends (real-time, free)",
    },
    {
        "name": "NOAA Climate Data Online",
        "url": "https://www.ncdc.noaa.gov/cdo-web/",
        "focus": "Weather and climate data (daily updates, free)",
    },
]

REQUIRED_PRICE_CLIMATE = 3
MAX_ITEMS = 10
SUGGESTION_KEYWORDS = [
    "cold brew",
    "nitro",
    "arabica",
    "robusta",
    "capsule",
    "pod",
    "instant",
    "matcha",
    "latte",
    "decaf",
    "herbal",
    "kombucha",
    "espresso",
    "single origin",
    "pour-over",
    "filter coffee",
    "chemex",
    "aeropress",
    "v60",
    "macchiato",
    "cortado",
    "flat white",
    "iced coffee",
    "frapp",
    "mocha",
    "chai",
    "botanical",
    "ginger",
    "turmeric",
    "functional",
    "mushroom coffee",
    "adaptogen",
    "tea latte",
]


def _format_summary(text: str, limit: int = 240) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def _build_article(
    entry: Dict[str, Any], source_name: str, topic: str
) -> Dict[str, Any]:
    published_ts = entry.get("published_ts")
    if published_ts:
        published_dt = datetime.fromtimestamp(published_ts)
    else:
        published_dt = datetime.utcnow()
    article = {
        "title": entry.get("title") or "Untitled story",
        "url": entry.get("link"),
        "summary": _format_summary(entry.get("summary", "")),
        "source": source_name,
        "topic": topic,
        "published": entry.get("published", published_dt.strftime("%Y-%m-%d %H:%M")),
        "published_iso": published_dt.isoformat(),
        "published_ts": int(published_dt.timestamp()),
    }
    text_blob = f"{article['title']} {article['summary']}".lower()
    article["interest_score"] = _estimate_interest_score(text_blob, topic)
    return article


def _estimate_interest_score(text: str, topic: str) -> float:
    hit_bonus = 0.0
    for keyword in SUGGESTION_KEYWORDS:
        if keyword in text:
            hit_bonus += 0.12
    topic_bias = TOPIC_WEIGHTS.get(topic, 0.5)
    base_score = 0.35 * topic_bias + hit_bonus
    return min(1.0, base_score + 0.1)


def _annotate_trend_scores(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not items:
        return items

    timestamps = [i.get("published_ts", 0) for i in items]
    min_ts = min(timestamps)
    max_ts = max(timestamps)
    ts_range = max(max_ts - min_ts, 1)

    scored_items = []
    for item in items:
        topic = item.get("topic", "general")
        recency_norm = (item.get("published_ts", min_ts) - min_ts) / ts_range
        topic_weight = TOPIC_WEIGHTS.get(topic, 0.5)
        source_bonus = SOURCE_BONUS.get(topic, 0.0)
        composite = 0.6 * recency_norm + 0.3 * topic_weight + 0.1 * source_bonus
        score = max(0.15, min(composite, 0.99))
        trend_percentage = int(round(score * 100))

        item["trend_score"] = trend_percentage
        scored_items.append(item)

    return scored_items


def _select_suggestion(items: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    suggestion = None
    best_score = 0.25
    for item in items:
        score = item.get("interest_score", 0.0)
        if score > best_score:
            suggestion = {
                "title": item["title"],
                "url": item["url"],
                "source": item["source"],
                "score": int(round(score * 100)),
                "summary": item.get("summary", ""),
            }
            best_score = score
    return suggestion


def _fetch_single_feed(
    config: Dict[str, Any]
) -> Tuple[str, str, List[Dict[str, Any]]]:
    """
    Fetch articles from a single RSS feed.
    Returns: (source_name, source_url, articles)
    """
    source_name = config["name"]
    source_url = config["url"]
    
    try:
        articles = parse_rss_feed(source_url, limit=15)
        return source_name, source_url, articles
    except Exception as e:
        print(f"Error fetching {source_name}: {e}")
        return source_name, source_url, []


def retrieve_coffee_news(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Retrieve top 10 trending coffee stories with guaranteed price/climate coverage.
    Uses parallel fetching to significantly improve performance.
    """
    collected: List[Dict[str, Any]] = []
    seen_signatures = set()
    sources: List[str] = []

    # Fetch all RSS feeds in parallel using ThreadPoolExecutor
    print(f"Fetching {len(SOURCE_CONFIGS)} RSS feeds in parallel...")
    with ThreadPoolExecutor(max_workers=len(SOURCE_CONFIGS)) as executor:
        # Submit all feed fetching tasks
        future_to_config = {
            executor.submit(_fetch_single_feed, config): config
            for config in SOURCE_CONFIGS
        }
        
        # Process completed feeds as they finish
        for future in as_completed(future_to_config):
            config = future_to_config[future]
            try:
                source_name, source_url, articles = future.result()
                sources.append(source_url)
                
                # Process articles from this feed
                for entry in articles:
                    url = entry.get("link")
                    title = (entry.get("title") or "").strip().lower()
                    signature = (url or "") + "|" + title
                    if not url or signature in seen_signatures:
                        continue
                    article = _build_article(entry, source_name, config["topic"])
                    collected.append(article)
                    seen_signatures.add(signature)
            except Exception as e:
                print(f"Error processing feed {config['name']}: {e}")
                # Continue with other feeds even if one fails
                continue

    if not collected:
        raise RuntimeError("No coffee intelligence could be collected from RSS sources.")

    collected.sort(key=lambda item: item["published_iso"], reverse=True)

    price_climate = [
        item for item in collected if item["topic"] in {"price", "climate"}
    ]
    selected: List[Dict[str, Any]] = []

    for item in price_climate:
        if len(selected) >= REQUIRED_PRICE_CLIMATE:
            break
        selected.append(item)

    if len(selected) < REQUIRED_PRICE_CLIMATE:
        available = REQUIRED_PRICE_CLIMATE - len(selected)
        raise RuntimeError(
            f"Only {len(selected)} price/climate stories found; "
            f"{available} more required to satisfy the AI-Coffee mandate."
        )

    selected_urls = {item["url"] for item in selected}
    for item in collected:
        if len(selected) >= MAX_ITEMS:
            break
        if item["url"] in selected_urls:
            continue
        selected.append(item)
        selected_urls.add(item["url"])

    selected = _annotate_trend_scores(selected[:MAX_ITEMS])

    suggestion = _select_suggestion(collected)

    state["news_items"] = selected
    state["news_sources"] = sorted(set(sources))
    state["intel_sources"] = INTEL_REFERENCES
    state["suggestion_of_day"] = suggestion

    print(
        f"Retrieved {len(selected)} curated items; "
        f"{sum(1 for i in selected if i['topic'] in {'price','climate'})} "
        "cover price or climate dynamics."
    )
    return state

