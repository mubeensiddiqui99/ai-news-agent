"""
Fetch step: pull recent AI news from free RSS feeds + Hacker News.
No API keys required. Returns a de-duplicated list of items.
"""

import time
from datetime import datetime, timedelta, timezone

import feedparser
import requests

from config import (
    RSS_FEEDS,
    HN_API,
    HN_QUERY_TERMS,
    HN_MIN_POINTS,
    HN_HITS_PER_PAGE,
    LOOKBACK_HOURS,
    MAX_ITEMS_TO_LLM,
)

USER_AGENT = "ai-news-agent/1.0 (personal daily brief)"


def _recent(published_struct, cutoff):
    """True if a feedparser time struct is newer than cutoff (or unknown)."""
    if not published_struct:
        return True  # keep items with no date rather than dropping signal
    published = datetime.fromtimestamp(time.mktime(published_struct), tz=timezone.utc)
    return published >= cutoff


def fetch_rss(cutoff):
    items = []
    for source_name, url in RSS_FEEDS:
        try:
            feed = feedparser.parse(url, agent=USER_AGENT)
            for entry in feed.entries[:15]:
                published = entry.get("published_parsed") or entry.get("updated_parsed")
                if not _recent(published, cutoff):
                    continue
                items.append(
                    {
                        "source": source_name,
                        "title": entry.get("title", "").strip(),
                        "url": entry.get("link", ""),
                        "summary": _clean(entry.get("summary", ""))[:500],
                        "points": None,
                    }
                )
        except Exception as exc:  # never let one bad feed kill the run
            print(f"[warn] RSS failed for {source_name}: {exc}")
    return items


def fetch_hackernews(cutoff):
    """Community-surfaced AI stories = the 'what's hot / hot takes' signal."""
    items = []
    cutoff_ts = int(cutoff.timestamp())
    query = " ".join(HN_QUERY_TERMS[:2])  # Algolia OR-search is broad; keep it light
    try:
        resp = requests.get(
            HN_API,
            params={
                "query": query,
                "tags": "story",
                "numericFilters": f"created_at_i>{cutoff_ts},points>{HN_MIN_POINTS}",
                "hitsPerPage": HN_HITS_PER_PAGE,
            },
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
        resp.raise_for_status()
        for hit in resp.json().get("hits", []):
            title = (hit.get("title") or "").strip()
            if not title:
                continue
            items.append(
                {
                    "source": "Hacker News",
                    "title": title,
                    "url": hit.get("url")
                    or f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                    "summary": "",
                    "points": hit.get("points", 0),
                }
            )
    except Exception as exc:
        print(f"[warn] Hacker News fetch failed: {exc}")
    return items


def _clean(html):
    """Strip tags crudely — the LLM only needs rough context."""
    import re

    text = re.sub(r"<[^>]+>", " ", html or "")
    return re.sub(r"\s+", " ", text).strip()


def _dedupe(items):
    seen_titles = set()
    unique = []
    for item in items:
        key = item["title"].lower()[:80]
        if key and key not in seen_titles:
            seen_titles.add(key)
            unique.append(item)
    return unique


def collect():
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS)
    rss = fetch_rss(cutoff)
    hn = fetch_hackernews(cutoff)

    # HN first (traction signal), then RSS. Dedupe, then cap.
    combined = _dedupe(hn + rss)
    print(f"[info] collected {len(rss)} RSS + {len(hn)} HN = {len(combined)} unique items")
    return combined[:MAX_ITEMS_TO_LLM]


if __name__ == "__main__":
    for it in collect():
        tag = f"[{it['points']}pts]" if it["points"] else ""
        print(f"- {it['source']} {tag}: {it['title']}")
