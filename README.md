# Prophecy Trading Academy: automated trader-mindset posts

Every day (or whatever schedule you set) a GitHub Action:

1. Asks Claude for an original mindset quote, caption and hashtags (rotating themes: discipline, patience, risk, handling losses, and more; recent quotes are never repeated).
2. Renders a branded 1080x1350 quote card (`src/render.py`, see `samples/`).
3. Commits the image so it has a public URL, then publishes it through the Instagram Graph API.

Run locally without posting: `pip install -r requirements.txt && ANTHROPIC_API_KEY=... python src/main.py --dry-run`

## One-time setup

**Instagram side (needed by the official API, no workaround):**
1. Switch the Instagram account to a Professional account (Business or Creator) and link it to a Facebook Page.
2. At developers.facebook.com create an app (type Business) and add the Instagram product.
3. Generate a token with `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, then exchange it for a long-lived token (60 days; a System User token in Business Manager does not expire, which is best for automation).
4. Find the Instagram Business account id: `GET /me/accounts` → page id → `GET /{page-id}?fields=instagram_business_account`.

**GitHub side:**
1. Create a public repo (images are served from its raw URL) and push this folder.
2. Add repository secrets: `ANTHROPIC_API_KEY`, `IG_USER_ID`, `IG_ACCESS_TOKEN`.
3. Adjust the `cron` line in `.github/workflows/post.yml`, then trigger once with "Run workflow" to test.

## Customizing
- Brand colors, fonts, name and handle: top of `src/render.py` (or env vars `BRAND_NAME`, `BRAND_HANDLE`, `FONT_DIR`).
- Voice, themes, rules: `THEMES` and `SYSTEM` in `src/generate.py`.
- Every caption ends with "Educational content only. Not financial advice."
