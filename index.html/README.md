# TRIONEX INDIA — Full Automation Pipeline (100% Free)

This robot runs **every day automatically** (even when your laptop is off) and:
1. 🔎 Finds trending topics in your niche (Google Trends + Google News — free, no key)
2. ✍️ Writes Hinglish captions/hooks/hashtags using free AI (Groq — free tier)
3. 📤 Auto-posts to your **Facebook Page** (text posts go live with zero clicks)
4. 📸 Auto-drafts **Instagram** posts and notifies you to add a Canva image (Instagram legally requires an image on every post — no tool can bypass that)
5. 🕵️ Tracks competitor public stats (followers, recent post engagement)

Everything below is a one-time setup. After that, it just runs.

---

## Before you start — what you need (all free)

| # | Thing | Where to get it | Cost |
|---|---|---|---|
| 1 | This code in a GitHub repo | You already have `trionex-india-toolkits` — use that or make a new repo | Free |
| 2 | Groq API key (for AI writing) | console.groq.com | Free, no card |
| 3 | Facebook Page Access Token | developers.facebook.com | Free |
| 4 | Instagram Business Account ID | Same Meta dashboard | Free |

---

## STEP 1 — Upload this folder to GitHub

1. Open your repo (`trionex-india-toolkits` or a new one called `trionex-automation`)
2. Click **Add file → Upload files**
3. Drag in **all these files, keeping the folder structure**:
   ```
   scripts/fetch_trends.py
   scripts/generate_content.py
   scripts/post_to_meta.py
   scripts/competitor_tracker.py
   scripts/run_pipeline.py
   config/niche.json
   .github/workflows/daily-content.yml
   requirements.txt
   README.md
   ```
   *(Tip: GitHub's upload box supports dragging entire folders — drag the whole `trionex-automation` folder in at once.)*
4. Commit changes.

---

## STEP 2 — Get your free Groq AI key (2 minutes)

1. Go to **https://console.groq.com/keys**
2. Sign up free (Google login works, no credit card ever asked)
3. Click **Create API Key**, name it `trionex-content`, copy the key (starts with `gsk_...`)
4. Keep this tab open — you'll paste it into GitHub in Step 5

---

## STEP 3 — Get your Facebook Page Access Token (10 minutes — the fiddly part)

1. Go to **https://developers.facebook.com/apps** and click **Create App**
2. Choose type: **"Other" → "Business"**
3. Name it anything, e.g. `TRIONEX Automation`
4. Once created, on the app dashboard, find **"Add Product"** → set up **Facebook Login** and **Instagram Graph API** (just click "Set Up" on both — no need to configure further yet)
5. Go to **Tools → Graph API Explorer** (top menu or search for it)
6. In Graph API Explorer:
   - Top right: select your new app from the dropdown
   - Click **"Get Token" → "Get User Access Token"**
   - Check these permissions: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`, `business_management`
   - Click **Generate Access Token**, log in and approve
7. In the query box, type: `me/accounts` and click **Submit** — this lists your Pages. Copy your **Page's `id`** and note it.
8. Still in that response, find your Page's `access_token` value — **copy this whole token**. This is a **Page Access Token** (short-lived, ~1-2 hours).

### Make the token long-lived (60 days, auto-renewable)
9. Go to **Tools → Access Token Debugger**, paste your Page token, click **Debug**
10. Click **"Extend Access Token"** at the bottom — this gives you a long-lived token (60 days)
11. Copy this final long-lived token — this is what goes into GitHub Secrets

*(Every ~60 days you'll need to repeat steps 9-10 to refresh it — Meta doesn't offer a truly permanent free token for personal apps. Set a phone reminder for day 55.)*

---

## STEP 4 — Get your Instagram Business Account ID

1. Still in **Graph API Explorer**, query: `me/accounts?fields=instagram_business_account`
2. Find your Page in the results — copy the `instagram_business_account.id` value. This is your `IG_BUSINESS_ID`.

*(If this field is empty, your Instagram isn't linked to your Facebook Page yet — go to your Page's Settings → Linked Accounts → Instagram, and connect it first.)*

---

## STEP 5 — Add your secrets to GitHub (so the robot can use them safely)

1. In your repo, go to **Settings → Secrets and variables → Actions**
2. Click **New repository secret** and add each of these one at a time:

| Name | Value |
|---|---|
| `GROQ_API_KEY` | the `gsk_...` key from Step 2 |
| `PAGE_ACCESS_TOKEN` | the long-lived token from Step 3 |
| `PAGE_ID` | your Facebook Page ID from Step 3 |
| `IG_BUSINESS_ID` | your Instagram Business ID from Step 4 |

*(GitHub Secrets are encrypted — nobody, including you, can view them again after saving, only the automation can use them. This is why we don't put them directly in the code.)*

---

## STEP 6 — Turn on the robot

1. Go to the **Actions** tab in your repo
2. You'll see "Daily TRIONEX Content Automation" listed — click it
3. Click **"Run workflow"** (top right) to test it manually right now
4. Wait ~1 minute, refresh — click into the run to see logs (green checkmark = success)
5. Check your **Facebook Page** — a new post should appear
6. Check your repo's **Issues tab** — you'll see an "[IG Ready]" issue with a Hinglish caption + image brief waiting for you

From here on, it runs **automatically every day at 8:30 AM IST** — no clicks needed.

---

## Publishing the Instagram queue (the one manual step, by design)

Instagram's rules require an image on every post — this protects you from ever accidentally posting a broken/blank post, so it's not really a downside. When you get the "[IG Ready]" GitHub Issue notification:

1. Open `ig_queue.md` in your repo to see the caption + image brief
2. Design the matching image in Canva (2 minutes using the Carousel/Story templates from your toolkit's Brand Kit tab)
3. Post it manually to Instagram with the generated caption (copy-paste from the issue)
4. Close the GitHub issue to mark it done

This keeps the AI's copywriting + trend research fully automatic, while keeping *you* in control of what visual represents your brand — which is the right call anyway for quality control.

---

## Customizing what it writes about

Edit `config/niche.json` any time:
- `trend_keywords` — the topics it searches for trends on
- `competitors` — Instagram usernames (public Business/Creator accounts only) to track
- `brand_voice_notes` — tune the tone
- `cta_keywords` — which DM keywords it tells people to use

Commit the change — next scheduled run picks it up automatically.

---

## Costs — the honest breakdown

| Component | Cost |
|---|---|
| GitHub Actions (the robot's engine) | Free — public repos get unlimited free minutes |
| Groq AI (writes captions) | Free tier: generous daily limit, more than enough for a few posts/day |
| Meta Graph API (posting) | Free, always |
| Google Trends / Google News | Free, no key needed |

**You will never be charged**, as long as you stay within Groq's free daily request limit (which a few posts a day won't come close to).

---

## Troubleshooting

- **"content_queue.json not found"** → `generate_content.py` failed, usually because `GROQ_API_KEY` is missing/wrong — check the secret.
- **Facebook post didn't appear** → check `PAGE_ACCESS_TOKEN` hasn't expired (60-day limit, see Step 3) or `PAGE_ID` is wrong.
- **Competitor report is empty** → the account might be a personal (not Business/Creator) account, or the username is misspelled in `config/niche.json`.
- **Want to test without actually posting?** → In repo Settings → Secrets and variables → Actions → **Variables** tab, add a variable `DRY_RUN` = `true`. Everything runs and logs what it *would* do, without posting live.
