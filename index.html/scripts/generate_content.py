"""
generate_content.py
Turns today's trend signals into ready-to-post Hinglish content using Groq's
free-tier LLM API (OpenAI-compatible, no credit card required for signup).

Get a free key at: https://console.groq.com/keys
Store it as a GitHub Secret named GROQ_API_KEY (see README.md).

Output: content_queue.json — list of {platform, hook, caption, hashtags, cta,
                                        image_brief, status}
"""

import json
import os
import sys
from datetime import datetime, timezone

import requests

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "niche.json")
TRENDS_PATH = os.path.join(os.path.dirname(__file__), "..", "trends_output.json")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "content_queue.json")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"

NUM_POSTS_PER_RUN = int(os.environ.get("POSTS_PER_RUN", "2"))


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_prompt(config, trends):
    headlines = "\n".join(f"- {t['headline']} (topic: {t['keyword']})" for t in trends["results"][:8])
    return f"""You are the social media copywriter for {config['brand_name']}, a {config['niche']} in India.

Brand voice: {config['brand_voice_notes']}
Write in {config['language']} (natural English + Hindi mix, like how Indian founders actually talk on Instagram — not textbook Hindi).

Here are this week's trending topics in this niche (India, real headlines):
{headlines}

Task: Generate {NUM_POSTS_PER_RUN} social media post ideas based on the MOST relevant trending topics above.
For each post, return a JSON object with these exact fields:
- "trend_used": which headline/topic inspired it
- "hook": a scroll-stopping first line (under 15 words)
- "caption": a full Instagram/Facebook caption (100-150 words, Hinglish, ends with a clear call-to-action using one of these DM keywords: {', '.join(config['cta_keywords'])})
- "hashtags": array of 8-10 relevant hashtags (mix of broad + niche + India-specific)
- "image_brief": a one-line description of what visual/graphic would pair with this post (for the human to design in Canva)
- "platform_fit": either "facebook_text_ok" (works as text-only post) or "needs_image" (Instagram-style, must have visual)

Return ONLY a valid JSON array of {NUM_POSTS_PER_RUN} objects. No markdown, no explanation, no code fences."""


def call_groq(prompt):
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not set. Add it as a GitHub Secret — see README.md")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8,
        "response_format": {"type": "json_object"}
    }
    resp = requests.post(GROQ_URL, headers=headers, json=body, timeout=60)
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    return text


def main():
    config = load_json(CONFIG_PATH)

    if not os.path.exists(TRENDS_PATH):
        print("[error] trends_output.json not found — run fetch_trends.py first.", file=sys.stderr)
        sys.exit(1)

    trends = load_json(TRENDS_PATH)

    if not trends["results"]:
        print("[warn] No trend signals found this run. Skipping content generation.")
        json.dump({"generated_at": datetime.now(timezone.utc).isoformat(), "posts": []},
                   open(OUTPUT_PATH, "w", encoding="utf-8"), indent=2)
        return

    prompt = build_prompt(config, trends)

    try:
        raw = call_groq(prompt)
        parsed = json.loads(raw)
        # Groq may wrap the array in a key when using json_object mode — handle both shapes
        posts = parsed if isinstance(parsed, list) else parsed.get("posts", parsed.get("results", []))
    except Exception as e:
        print(f"[error] Content generation failed: {e}", file=sys.stderr)
        posts = []

    for p in posts:
        p["status"] = "pending_review"
        p["generated_at"] = datetime.now(timezone.utc).isoformat()

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "posts": posts
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(posts)} post drafts -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
