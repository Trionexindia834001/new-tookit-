"""
post_to_meta.py
Publishes generated content:
  - Facebook Page posts (text-only) -> published automatically via Graph API
  - Instagram posts -> Instagram's API REQUIRES an image/video for every post
    (this is a Meta platform rule, not something any tool can bypass), so
    these are queued into ig_queue.md AND opened as a GitHub Issue so you
    get notified to attach a Canva image and hit "approve" (see README.md
    for the one-click Instagram publish step).

Required GitHub Secrets:
  PAGE_ACCESS_TOKEN   - long-lived Facebook Page access token
  PAGE_ID             - your Facebook Page ID
  IG_BUSINESS_ID      - your Instagram Business Account ID (linked to the page)
"""

import json
import os
import sys
from datetime import datetime, timezone

import requests

QUEUE_PATH = os.path.join(os.path.dirname(__file__), "..", "content_queue.json")
IG_QUEUE_MD = os.path.join(os.path.dirname(__file__), "..", "ig_queue.md")
LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "post_log.json")

GRAPH_VERSION = "v19.0"
PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN", "")
PAGE_ID = os.environ.get("PAGE_ID", "")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
GITHUB_REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "")
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"


def load_queue():
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def post_to_facebook(post):
    message = f"{post['hook']}\n\n{post['caption']}\n\n" + " ".join(post['hashtags'])
    if DRY_RUN or not PAGE_ACCESS_TOKEN:
        print(f"[dry-run] Would post to Facebook:\n{message}\n")
        return {"success": True, "dry_run": True}

    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{PAGE_ID}/feed"
    resp = requests.post(url, data={"message": message, "access_token": PAGE_ACCESS_TOKEN})
    if resp.status_code == 200:
        return {"success": True, "response": resp.json()}
    else:
        print(f"[error] Facebook post failed: {resp.text}", file=sys.stderr)
        return {"success": False, "error": resp.text}


def queue_for_instagram(post):
    """Instagram needs an image — write to a markdown queue + open a GitHub issue reminder."""
    entry = (
        f"## {post.get('hook','Untitled')}\n\n"
        f"**Trend used:** {post.get('trend_used','-')}\n\n"
        f"**Caption:**\n{post.get('caption','')}\n\n"
        f"**Hashtags:** {' '.join(post.get('hashtags', []))}\n\n"
        f"**Image brief for Canva:** {post.get('image_brief','')}\n\n"
        f"**Status:** ⏳ waiting for image — design in Canva, then post manually or use the "
        f"'Publish with image' step in README.md\n\n---\n\n"
    )
    with open(IG_QUEUE_MD, "a", encoding="utf-8") as f:
        f.write(entry)

    if GITHUB_TOKEN and GITHUB_REPOSITORY:
        try:
            api_url = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/issues"
            headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github+json"}
            body = {
                "title": f"[IG Ready] {post.get('hook','New Instagram post')}",
                "body": entry,
                "labels": ["instagram-queue"]
            }
            requests.post(api_url, headers=headers, json=body, timeout=20)
        except Exception as e:
            print(f"[warn] Could not create GitHub issue reminder: {e}", file=sys.stderr)


def main():
    if not os.path.exists(QUEUE_PATH):
        print("[error] content_queue.json not found — run generate_content.py first.", file=sys.stderr)
        sys.exit(1)

    queue = load_queue()
    posts = queue.get("posts", [])
    log = []

    for post in posts:
        fit = post.get("platform_fit", "needs_image")
        if fit == "facebook_text_ok":
            result = post_to_facebook(post)
            log.append({"platform": "facebook", "hook": post.get("hook"), "result": result,
                        "timestamp": datetime.now(timezone.utc).isoformat()})
        else:
            queue_for_instagram(post)
            log.append({"platform": "instagram", "hook": post.get("hook"), "result": "queued_for_image",
                        "timestamp": datetime.now(timezone.utc).isoformat()})

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)

    print(f"Processed {len(posts)} posts. See post_log.json and ig_queue.md")


if __name__ == "__main__":
    main()
