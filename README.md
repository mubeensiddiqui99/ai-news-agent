# 🤖 AI Daily Brief Agent

A zero-cost AI agent that emails you a daily brief of the hottest AI news, a
sharp "hot take", and one concrete thing to learn that week.

**Stack (100% free):** Python · Google Gemini (free tier) · Resend email (free tier) · GitHub Actions cron.

```
fetch (RSS + Hacker News)  →  think (Gemini ranks + writes)  →  send (email)
```

## How it works
- `src/fetch_news.py` — pulls recent AI items from free RSS feeds + Hacker News (no API keys).
- `src/generate_brief.py` — sends items to Gemini, gets back a ranked HTML brief with a hot take + what-to-learn.
- `src/send_email.py` — emails it via Resend (or Gmail SMTP).
- `src/main.py` — orchestrates fetch → think → send.
- `.github/workflows/daily.yml` — runs it every day, free, on GitHub's servers.

## Setup (about 10 minutes)

### 1. Get free API keys
| Key | Where | Free? |
|---|---|---|
| `GEMINI_API_KEY` | https://aistudio.google.com/apikey | ✅ Yes |
| `RESEND_API_KEY` | https://resend.com → API Keys | ✅ 100 emails/day |

> With Resend's default sender `onboarding@resend.dev` you can only email the
> address you signed up with — perfect for a personal brief. To send anywhere,
> verify a domain in Resend and set `FROM_EMAIL` to it.

### 2. Test locally (optional)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill in your keys
export $(grep -v '^#' .env | xargs)   # load env vars
python src/main.py            # should email you a brief
```

### 3. Deploy on GitHub Actions (free forever)
1. Create a **new GitHub repo** and push this folder.
2. Repo → **Settings → Secrets and variables → Actions → New repository secret**. Add:
   - `GEMINI_API_KEY`
   - `RESEND_API_KEY`
   - `TO_EMAIL` (your email)
   - `FROM_EMAIL` = `onboarding@resend.dev` (or your verified domain)
   - `EMAIL_PROVIDER` = `resend`
3. Repo → **Actions** tab → select **AI Daily Brief** → **Run workflow** to test now.
4. Done. It now runs daily at the cron time in `daily.yml`.

## Customize
- **Timing:** edit the `cron` line in `.github/workflows/daily.yml` (UTC).
  Pakistan (PKT, UTC+5): `0 3 * * *` = 8:00 AM.
- **Sources:** add/remove feeds in `src/config.py` → `RSS_FEEDS`.
- **Tone / sections:** edit the prompt in `src/generate_brief.py`.
- **Model:** change `GEMINI_MODEL` in `config.py` (e.g. `gemini-2.5-flash`).

## Cost
$0. Gemini free tier + Resend free tier + GitHub Actions free minutes (public
repos are unlimited; private repos get 2,000 free min/month — this uses ~1/day).
