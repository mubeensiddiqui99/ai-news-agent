"""
Send step: deliver the brief by email.

Default: Resend HTTP API (free tier, no SMTP). Set EMAIL_PROVIDER=gmail to use
Gmail SMTP instead (see the gmail function below).
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import requests


def send_via_resend(subject, html_body):
    api_key = os.environ["RESEND_API_KEY"]
    to_email = os.environ["TO_EMAIL"]
    from_email = os.environ.get("FROM_EMAIL", "onboarding@resend.dev")

    resp = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "from": f"AI Daily Brief <{from_email}>",
            "to": [to_email],
            "subject": subject,
            "html": html_body,
        },
        timeout=30,
    )
    resp.raise_for_status()
    print(f"[info] email sent via Resend -> {to_email} (id={resp.json().get('id')})")


def send_via_gmail(subject, html_body):
    """Alternative: Gmail SMTP. Needs a Google App Password (not your login pw)."""
    user = os.environ["GMAIL_USER"]
    app_password = os.environ["GMAIL_APP_PASSWORD"]
    to_email = os.environ["TO_EMAIL"]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(user, app_password)
        server.sendmail(user, to_email, msg.as_string())
    print(f"[info] email sent via Gmail -> {to_email}")


def send(subject, html_body):
    provider = os.environ.get("EMAIL_PROVIDER", "resend").lower()
    if provider == "gmail":
        send_via_gmail(subject, html_body)
    else:
        send_via_resend(subject, html_body)
