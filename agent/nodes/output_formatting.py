"""Node for formatting final output report"""

import asyncio
import os
import aiofiles
from datetime import datetime
from html import escape
from typing import Any, Dict, List

TOPIC_LABELS = {
    "price": "Market & Prices",
    "climate": "Climate Impact",
    "brewing": "Brewing Innovations",
    "community": "Community Pulse",
    "innovation": "Product & Tech",
    "general": "Supply & Trade",
}

TOPIC_COLORS = {
    "price": "#ff7b54",
    "climate": "#00a790",
    "brewing": "#c084fc",
    "community": "#ffbf69",
    "innovation": "#00b4d8",
    "general": "#7d6cff",
}


def _trend_label(score: int) -> str:
    if score >= 85:
        return "Surging"
    if score >= 70:
        return "Rising"
    if score >= 55:
        return "Stable"
    return "Emerging"


def _markdown_card(idx: int, item: Dict[str, Any]) -> str:
    lines = [
        f"### {idx}. {item['title']}",
        f"- **Source:** {item.get('source', 'Unknown')} ({item.get('published', 'n/a')})",
        f"- **Focus:** {TOPIC_LABELS.get(item.get('topic'), 'General Coffee Intelligence')}",
    ]
    summary = item.get("summary", "").strip()
    if summary:
        lines.append(f"- **Insight:** {summary}")
    trend = item.get("trend_score")
    if trend is not None:
        lines.append(f"- **Trend Pulse:** 📈 {trend}% {_trend_label(trend)}")
    lines.append(f"- **URL:** {item['url']}")
    return "\n".join(lines) + "\n\n---\n\n"


def _render_suggestion_markdown(suggestion: Dict[str, Any]) -> str:
    lines = []
    lines.append("## Suggestion of the Day\n\n")
    lines.append(f"**{suggestion['title']}**\n\n")
    lines.append(f"- **Community Score:** {suggestion['score']}%\n")
    if suggestion.get("summary"):
        lines.append(f"- **Why it resonates:** {suggestion['summary']}\n")
    lines.append(f"- **Source:** [{suggestion['source']}]({suggestion['url']})\n\n")
    return "".join(lines)


def _build_markdown(
    news_items: List[Dict[str, Any]],
    news_sources: List[str],
    intel_sources: List[Dict[str, str]],
    suggestion_of_day: Dict[str, Any] | None,
) -> str:
    lines = []
    lines.append("# AI-Coffee Ecosystem Core – Daily Intelligence Brief\n")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("---\n\n")

    lines.append("## Top 10 Signals\n\n")
    if not news_items:
        lines.append("No news items were retrieved.\n")
    else:
        for idx, item in enumerate(news_items, 1):
            lines.append(_markdown_card(idx, item))

    if suggestion_of_day:
        lines.append(_render_suggestion_markdown(suggestion_of_day))

    lines.append("## Source URLs\n\n")
    if news_sources:
        for source in sorted(set(news_sources)):
            lines.append(f"- {source}\n")
    else:
        lines.append("- No sources recorded.\n")

    if intel_sources:
        lines.append("\n## Extended Intelligence Sources\n\n")
        for ref in intel_sources:
            lines.append(f"- **{ref['name']}** ({ref['url']}): {ref['focus']}\n")

    return "".join(lines)


def _html_card(idx: int, item: Dict[str, Any]) -> str:
    title = escape(item.get("title", "Untitled Story"))
    source = escape(item.get("source", "Unknown"))
    summary = escape(item.get("summary", "").strip())
    url = escape(item.get("url", "#"))
    topic = item.get("topic", "general")
    topic_label = TOPIC_LABELS.get(topic, "Coffee Intelligence")
    badge_color = TOPIC_COLORS.get(topic, "#555")
    published = escape(item.get("published", "Recently updated"))

    trend_score = item.get("trend_score", 55)
    trend_label = _trend_label(trend_score)

    return "\n".join(
        [
            '    <article class="news-item">',
            "      <div class=\"news-content\">",
            f"        <div class=\"news-meta\"><span class=\"badge\" style=\"background:{badge_color}\">{escape(topic_label)}</span><span class=\"meta-text\">{published} · {source}</span></div>",
            f"        <h2>{idx}. {title}</h2>",
            f"        <p>{summary or 'Fresh insight from the coffee ecosystem.'}</p>",
            "        <div class=\"trend-indicator\">",
            "          <div class=\"trend-graph\">",
            "            <svg viewBox=\"0 0 100 20\" preserveAspectRatio=\"none\">",
            "              <polyline points=\"0,18 20,12 40,15 60,8 80,10 100,2\" />",
            "            </svg>",
            f"            <div class=\"trend-percentage\">{trend_score}%</div>",
            "          </div>",
            f"          <span class=\"trend-label\">{trend_label}</span>",
            "        </div>",
            f'        <a href="{url}" target="_blank" rel="noopener">Read full story →</a>',
            "      </div>",
            "    </article>",
        ]
    )


def _render_suggestion_html(suggestion: Dict[str, Any]) -> str:
    title = escape(suggestion["title"])
    source = escape(suggestion["source"])
    url = escape(suggestion["url"])
    score = suggestion["score"]
    summary = escape(suggestion.get("summary", "Community favorite today."))

    return "\n".join(
        [
            '    <section class="suggestion">',
            "      <h2>Suggestion of the Day</h2>",
            f"      <p class=\"suggestion-title\">{title}</p>",
            f"      <p class=\"suggestion-score\">Community approval: {score}%</p>",
            f"      <p>{summary}</p>",
            f'      <a href="{url}" target="_blank" rel="noopener">Source: {source}</a>',
            "    </section>",
        ]
    )


def _build_html(
    news_items: List[Dict[str, Any]],
    news_sources: List[str],
    intel_sources: List[Dict[str, str]],
    suggestion_of_day: Dict[str, Any] | None,
) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hero_count = len(news_items)
    price_climate_count = sum(
        1 for item in news_items if item.get("topic") in {"price", "climate"}
    )

    lines = [
        "<!DOCTYPE html>",
        "<html lang=\"en\">",
        "<head>",
        "  <meta charset=\"UTF-8\" />",
        "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />",
        "  <title>AI-Coffee Ecosystem Core Digest</title>",
        "  <style>",
        "    :root {",
        "      --bg: #0f172a;",
        "      --card-bg: #111c33;",
        "      --text: #f8fafc;",
        "      --muted: #94a3b8;",
        "      --accent: linear-gradient(135deg, #ff7b54, #c084fc);",
        "    }",
        "    * { box-sizing: border-box; font-family: 'Inter', system-ui, sans-serif; }",
        "    body { margin:0; padding:0; background:var(--bg); color:var(--text); }",
        "    .container { max-width: 1100px; margin:0 auto; padding:2rem 1.5rem 4rem; }",
        "    .hero { text-align:center; padding:2.5rem 1rem; border-radius:24px;",
        "            background:var(--accent); color:#fff; margin-bottom:2rem; box-shadow:0 25px 70px rgba(0,0,0,0.35); }",
        "    .hero h1 { margin:0; font-size:2.3rem; }",
        "    .hero p { margin:0.75rem 0 0; font-size:1rem; }",
        "    .metrics { display:flex; justify-content:center; gap:2rem; margin-top:1.5rem; flex-wrap:wrap; }",
        "    .metric-card { background:rgba(15,23,42,0.2); padding:0.75rem 1.5rem; border-radius:16px; font-weight:600; }",
        "    .news-grid { display:flex; flex-direction:column; gap:1.25rem; margin-top:2rem; }",
        "    .news-item { display:flex; gap:1.25rem; background:var(--card-bg); border-radius:18px; overflow:hidden; box-shadow:0 15px 40px rgba(0,0,0,0.25); padding:1.5rem; }",
        "    .news-content { flex:1; }",
        "    .news-content h2 { margin:0.35rem 0 0.75rem; }",
        "    .news-content p { color:var(--muted); line-height:1.5; }",
        "    .news-content a { display:inline-block; margin-top:0.75rem; color:#38bdf8; text-decoration:none; font-weight:600; }",
        "    .news-content a:hover { text-decoration:underline; }",
        "    .news-meta { display:flex; align-items:center; gap:0.75rem; flex-wrap:wrap; font-size:0.9rem; color:var(--muted); }",
        "    .badge { padding:0.25rem 0.75rem; border-radius:999px; font-size:0.78rem; font-weight:600; color:#0f172a; }",
        "    .trend-indicator { margin:0.75rem 0 0.5rem; display:flex; align-items:center; gap:0.75rem; }",
        "    .trend-graph { display:flex; align-items:center; gap:0.35rem; background:#0b1222; padding:0.4rem 0.6rem; border-radius:999px; }",
        "    .trend-graph svg { width:80px; height:18px; stroke:#38bdf8; stroke-width:2.2; fill:none; }",
        "    .trend-percentage { font-weight:700; color:#f8fafc; }",
        "    .trend-label { font-size:0.85rem; color:#9ee37d; font-weight:600; }",
        "    .sources { margin-top:3rem; background:var(--card-bg); padding:1.5rem; border-radius:18px; }",
        "    .suggestion { margin-top:2rem; background:var(--card-bg); padding:1.5rem; border-radius:18px; box-shadow:0 10px 30px rgba(0,0,0,0.25); }",
        "    .suggestion-title { font-size:1.3rem; font-weight:700; margin:0.2rem 0; }",
        "    .suggestion-score { color:#9ee37d; font-weight:600; margin-bottom:0.5rem; }",
        "    .sources h2 { margin-top:0; }",
        "    .sources ul { columns:2; gap:1.5rem; padding-left:1.2rem; }",
        "    .sources li { margin-bottom:0.4rem; }",
        "    .sources a { color:#38bdf8; text-decoration:none; }",
        "    @media (max-width: 720px) {",
        "       .news-item { flex-direction:column; }",
        "       .image-wrap { flex:auto; height:220px; }",
        "    }",
        "  </style>",
        "</head>",
        "<body>",
        "  <div class=\"container\">",
        "    <header class=\"hero\">",
        "      <h1>AI-Coffee Ecosystem Core</h1>",
        f"      <p>Live intelligence on prices, climate pressure, brewing art, and community pulse — generated {escape(timestamp)}.</p>",
        "      <div class=\"metrics\">",
        f"        <div class=\"metric-card\">{hero_count} curated trends</div>",
        f"        <div class=\"metric-card\">{price_climate_count} price & climate alerts</div>",
        "      </div>",
        "    </header>",
    ]

    lines.append("    <section class=\"news-grid\">")
    if not news_items:
        lines.append("      <p>No news items were retrieved.</p>")
    else:
        for idx, item in enumerate(news_items, 1):
            lines.append(_html_card(idx, item))
    lines.append("    </section>")

    if suggestion_of_day:
        lines.append(_render_suggestion_html(suggestion_of_day))

    lines.append('    <section class="sources">')
    lines.append("      <h2>Signals Collected From</h2>")
    if news_sources:
        lines.append("      <ul>")
        for source in sorted(set(news_sources)):
            safe_source = escape(source)
            lines.append(
                f'        <li><a href="{safe_source}" target="_blank" rel="noopener">{safe_source}</a></li>'
            )
        lines.append("      </ul>")
    else:
        lines.append("      <p>No sources recorded.</p>")
    lines.append("    </section>")

    if intel_sources:
        lines.append('    <section class="sources">')
        lines.append("      <h2>Strategic Intelligence References</h2>")
        lines.append("      <ul>")
        for ref in intel_sources:
            lines.append(
                f'        <li><strong>{escape(ref["name"])}</strong> – <a href="{escape(ref["url"])}" target="_blank" rel="noopener">{escape(ref["url"])}</a><br /><span class="meta-text">{escape(ref["focus"])}</span></li>'
            )
        lines.append("      </ul>")
        lines.append("    </section>")

    lines.append("  </div>")
    lines.append("</body>")
    lines.append("</html>")

    return "\n".join(lines)


async def format_output(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format final markdown and HTML reports listing top 10 coffee news stories.
    Uses async file I/O for better performance.
    """
    news_items = state.get("news_items", [])
    news_sources = state.get("news_sources", [])
    intel_sources = state.get("intel_sources", [])
    suggestion_of_day = state.get("suggestion_of_day")
    markdown_report = _build_markdown(
        news_items, news_sources, intel_sources, suggestion_of_day
    )
    html_report = _build_html(
        news_items, news_sources, intel_sources, suggestion_of_day
    )

    os.makedirs("output", exist_ok=True)
    report_path = "output/coffee_industry_report.md"
    report_html_path = "output/coffee_industry_report.html"

    # Write files asynchronously in parallel
    async def write_markdown():
        async with aiofiles.open(report_path, "w", encoding="utf-8") as f_md:
            await f_md.write(markdown_report)
    
    async def write_html():
        async with aiofiles.open(report_html_path, "w", encoding="utf-8") as f_html:
            await f_html.write(html_report)
    
    await asyncio.gather(write_markdown(), write_html())

    state["report_path"] = report_path
    state["report_html_path"] = report_html_path
    print(f"Markdown report saved to {report_path}")
    print(f"HTML report saved to {report_html_path}")

    print("\n" + "=" * 60)
    print("COFFEE INDUSTRY NEWS DIGEST SUMMARY")
    print("=" * 60)
    print(f"\nNews Items Collected: {len(news_items)}")
    print(f"Markdown Report: {report_path}")
    print(f"HTML Report: {report_html_path}")
    print("=" * 60)

    return state

