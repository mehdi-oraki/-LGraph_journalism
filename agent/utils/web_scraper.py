"""Web scraping utilities for coffee intelligence gathering"""

import asyncio
import random
import time
from typing import List, Dict, Any, Optional

import aiohttp
import feedparser
import requests
from bs4 import BeautifulSoup


def get_user_agent() -> str:
    """Return a random user agent to avoid blocking"""
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    ]
    return random.choice(user_agents)


def fetch_webpage(url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
    """Fetch and parse a webpage"""
    headers = {"User-Agent": get_user_agent()}
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return BeautifulSoup(response.content, "lxml")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def _extract_image(entry: Any) -> Optional[str]:
    """Best-effort extraction of image URL from RSS entry metadata."""
    media = entry.get("media_content") or entry.get("media_thumbnail")
    if media:
        candidate = media[0].get("url")
        if candidate:
            return candidate
    if "image" in entry:
        image_field = entry.get("image")
        if isinstance(image_field, dict):
            return image_field.get("href") or image_field.get("url")
        if isinstance(image_field, str):
            return image_field
    if "links" in entry:
        for link in entry.links:
            if getattr(link, "rel", "") == "enclosure" and getattr(link, "type", "").startswith(
                "image/"
            ):
                return getattr(link, "href", None)
    return None


async def parse_rss_feed_async(url: str, limit: int = 15) -> List[Dict[str, Any]]:
    """Parse RSS feed asynchronously and return structured news items with metadata."""
    try:
        headers = {"User-Agent": get_user_agent()}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=30)) as response:
                content = await response.read()
                feed = feedparser.parse(content)
                articles: List[Dict[str, Any]] = []
                for entry in feed.entries[:limit]:
                    image_url = _extract_image(entry)
                    published_struct = entry.get("published_parsed")
                    published_ts = (
                        int(time.mktime(published_struct)) if published_struct else None
                    )
                    raw_summary = entry.get("summary", entry.get("description", "")) or ""
                    clean_summary = BeautifulSoup(raw_summary, "html.parser").get_text(
                        " ", strip=True
                    )
                    articles.append(
                        {
                            "title": entry.get("title", ""),
                            "link": entry.get("link", ""),
                            "summary": clean_summary,
                            "published": entry.get("published", ""),
                            "published_ts": published_ts,
                            "image_url": image_url,
                        }
                    )
                return articles
    except Exception as e:
        print(f"Error parsing RSS feed {url}: {e}")
        return []


def parse_rss_feed(url: str, limit: int = 15) -> List[Dict[str, Any]]:
    """Parse RSS feed synchronously (backward compatibility)."""
    try:
        feed = feedparser.parse(url)
        articles: List[Dict[str, Any]] = []
        for entry in feed.entries[:limit]:
            image_url = _extract_image(entry)
            published_struct = entry.get("published_parsed")
            published_ts = (
                int(time.mktime(published_struct)) if published_struct else None
            )
            raw_summary = entry.get("summary", entry.get("description", "")) or ""
            clean_summary = BeautifulSoup(raw_summary, "html.parser").get_text(
                " ", strip=True
            )
            articles.append(
                {
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "summary": clean_summary,
                    "published": entry.get("published", ""),
                    "published_ts": published_ts,
                    "image_url": image_url,
                }
            )
        return articles
    except Exception as e:
        print(f"Error parsing RSS feed {url}: {e}")
        return []

