"""
Entry point: fetch -> think -> send. Run daily by GitHub Actions.
"""

from datetime import datetime, timezone

from config import EMAIL_SUBJECT_PREFIX
from fetch_news import collect
from generate_brief import build_brief, wrap_email
from send_email import send


def main():
    date_str = datetime.now(timezone.utc).strftime("%A, %d %B %Y")

    print("[step] fetching news...")
    items = collect()
    if not items:
        print("[warn] no items found today — sending a heads-up instead.")
        body = wrap_email(
            "<p>No fresh AI news matched today's filters. "
            "Check your sources in <code>config.py</code>.</p>",
            date_str,
        )
        send(f"{EMAIL_SUBJECT_PREFIX} — {date_str} (quiet day)", body)
        return

    print(f"[step] generating brief from {len(items)} items...")
    html_body = build_brief(items)
    email_html = wrap_email(html_body, date_str)

    print("[step] sending email...")
    send(f"{EMAIL_SUBJECT_PREFIX} — {date_str}", email_html)
    print("[done] daily brief delivered.")


if __name__ == "__main__":
    main()
