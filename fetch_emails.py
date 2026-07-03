import datetime
import email
import imaplib
import re
from email import policy

from bs4 import BeautifulSoup

import config


def connect():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(config.GMAIL_USER, config.GMAIL_APP_PASSWORD)
    return mail


def fetch_job_emails(mail, hours=24):
    mail.select("inbox")
    since_date = (datetime.date.today() - datetime.timedelta(hours=hours)).strftime(
        "%d-%b-%Y"
    )
    status, messages = mail.search(None, f"(UNSEEN SINCE {since_date})")
    jobs = []

    for num in messages[0].split():
        typ, data = mail.fetch(num, "(RFC822)")
        for response_part in data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1], policy=policy.default)
                body = get_email_body(msg)
                job = extract_job_from_body(body, msg["subject"])
                if job:
                    jobs.append(job)
    return jobs


def get_email_body(msg):
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            cdisp = str(part.get("Content-Disposition"))
            if ctype == "text/plain" and "attachment" not in cdisp:
                body = part.get_payload(decode=True).decode(errors="replace")
                break
            elif ctype == "text/html" and not body:
                html = part.get_payload(decode=True).decode(errors="replace")
                soup = BeautifulSoup(html, "lxml")
                body = soup.get_text()
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            body = payload.decode(errors="replace")
    return body


def extract_job_from_body(body, subject):
    job = {}
    # Extract first URL as the job link
    urls = re.findall(r"(https?://\S+)", body)
    job["link"] = urls[0] if urls else ""

    # Use first non-empty line as potential title
    lines = [l.strip() for l in body.splitlines() if l.strip()]
    job["title"] = lines[0] if lines else subject

    # Date posted
    date_match = re.search(
        r"(Posted|Date):\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4}|\d{4}-\d{2}-\d{2})", body
    )
    if date_match:
        job["date_posted"] = date_match.group(2)
    else:
        job["date_posted"] = "unknown"

    # Company name
    comp_match = re.search(r"(?:at|Company|Organisation):\s*(.+)", body)
    job["company"] = comp_match.group(1).strip() if comp_match else "Unknown"

    # Full body as description
    job["description"] = body
    return job
