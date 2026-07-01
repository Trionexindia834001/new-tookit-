"""
competitor_tracker.py
Pulls PUBLIC stats for competitor Instagram Business/Creator accounts using
Meta's official "Business Discovery" endpoint. This is the only legal,
free way to get competitor data — it does not require their permission
because they've made their account a public Business/Creator profile,
but it only returns what's already public (followers, recent post
captions, like/comment counts). It cannot see private accounts, DMs,
audience demographics, or anything not already visible on their profile.

Required GitHub Secrets:
  PAGE_ACCESS_TOKEN   - same token used for posting
  IG_BUSINESS_ID      - YOUR Instagram Business Account ID

Edit config/niche.json -> "competitors" with their Instagram usernames
(no @ symbol, must be public Business/Creator accounts, not personal).
"""

import json
import os
import sys
from datetime import datetime, timezone

import requests

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "niche.json")
OUTPUT_JSON = os.path.join(os.path.dirname(__file__), "..", "competitor_report.json")
OUTPUT_MD = os.path.join(os.path.dirname(__file__), "..", "competitor_report.md")

GRAPH_VERSION = "v19.0"
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN", "")
IG_BUSINESS_ID = os.environ.get("IG_BUSINESS_ID", "")
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_competitor(username):
    if DRY_RUN or not PAGE_ACCESS_TOKEN or not IG_BUSINESS_ID:
        print(f"[dry-run] Would fetch business_discovery for @{username}")
        return {"username": username, "dry_run": True}

    fields = (
        "business_discovery.username({username})"
        "{{followers_count,media_count,name,biography,"
        "media.limit(5){{caption,like_count,comments_count,timestamp,permalink}}}}"
    ).format(username=username)

    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{IG_BUSINESS_ID}"
    params = {"fields": fields, "access_token": PAGE_ACCESS_TOKEN}
    resp = requests.get(url, params=params, timeout=30)

    if resp.status_code == 200:
        data = resp.json().get("business_discovery", {})
        data["username"] = username
        return data
    else:
        print(f"[warn] Could not fetch @{username}: {resp.text}", file=sys.stderr)
        return {"username": username, "error": resp.text}


def to_markdown(results):
    lines = [f"# Competitor Report — {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n"]
    for r in results:
        if r.get("error") or r.get("dry_run"):
            lines.append(f"## @{r['username']}\n*(no data — check DRY_RUN / access token / username)*\n")
            continue
        lines.append(f"## @{r['username']} — {r.get('name','')}")
        lines.append(f"- Followers: {r.get('followers_count','?')}")
        lines.append(f"- Total posts: {r.get('media_count','?')}")
        lines.append(f"- Bio: {r.get('biography','')}")
        media = r.get("media", {}).get("data", [])
        if media:
            lines.append("- Recent posts:")
            for m in media:
                lines.append(f"  - \"{(m.get('caption') or '')[:80]}...\" — "
                              f"❤️ {m.get('like_count','?')} 💬 {m.get('comments_count','?')} "
                              f"[link]({m.get('permalink','')})")
        lines.append("")
    return "\n".join(lines)


def main():
    config = load_config()
    competitors = config.get("competitors", [])

    if not competitors:
        print("[info] No competitors listed in config/niche.json — skipping.")
        return

    results = [fetch_competitor(u) for u in competitors]

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"generated_at": datetime.now(timezone.utc).isoformat(), "competitors": results},
                   f, indent=2, ensure_ascii=False)

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(to_markdown(results))

    print(f"Competitor report saved -> {OUTPUT_MD}")


if __name__ == "__main__":
    main()
