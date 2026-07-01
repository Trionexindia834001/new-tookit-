"""
fetch_trends.py
Pulls fresh, free trend signals for the configured niche keywords.

Sources (all free, no API key required):
  1. Google News RSS  -> reliable headline-level trend signal
  2. Google Trends (via pytrends, unofficial) -> relative interest score
     (wrapped in try/except because Google occasionally rate-limits;
      the pipeline should never fail just because Trends is unavailable)

Output: trends_output.json — a ranked list of {keyword, headline, source, score}
"""

import json
import os
import sys
from datetime import datetime, timezone

import feedparser
import requests

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "niche.json")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "trends_output.json")


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_news_for_keyword(keyword: str, max_items: int = 3):
    """Free Google News RSS — no key needed."""
    url = f"https://news.google.com/rss/search?q={requests.utils.quote(keyword)}&hl=en-IN&gl=IN&ceid=IN:en"
    items = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:max_items]:
            items.append({
                "keyword": keyword,
                "headline": entry.get("title", "").split(" - ")[0].strip(),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "source": "google_news"
            })
    except Exception as e:
        print(f"[warn] Google News fetch failed for '{keyword}': {e}", file=sys.stderr)
    return items


def fetch_trends_score(keywords: list):
    """Optional bonus signal from Google Trends. Never fatal if it fails."""
    scores = {}
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="en-IN", tz=330)
        # pytrends allows max 5 keywords per request
        for i in range(0, len(keywords), 5):
            batch = keywords[i:i + 5]
            pytrends.build_payload(batch, timeframe="now 7-d", geo="IN")
            data = pytrends.interest_over_time()
            if not data.empty:
                for kw in batch:
                    if kw in data.columns:
                        scores[kw] = int(data[kw].iloc[-1])
    except Exception as e:
        print(f"[info] Google Trends unavailable this run (non-fatal): {e}", file=sys.stderr)
    return scores


def main():
    config = load_config()
    keywords = config["trend_keywords"]

    all_items = []
    for kw in keywords:
        all_items.extend(fetch_news_for_keyword(kw))

    trend_scores = fetch_trends_score(keywords)
    for item in all_items:
        item["trend_score"] = trend_scores.get(item["keyword"], None)

    # Rank: items with a trend score first (higher = better), then by recency
    all_items.sort(key=lambda x: (x["trend_score"] is None, -(x["trend_score"] or 0)))

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "niche": config["niche"],
        "results": all_items[:15]  # top 15 trend signals
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(output['results'])} trend signals to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
