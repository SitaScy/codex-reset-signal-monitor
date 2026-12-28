#!/usr/bin/env python3
"""Send one reset alert through the existing QQ SMTP account.

The message payload arrives on stdin. Credentials are read only from the
process environment and are never printed.
"""
import hashlib
import json
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from email.utils import formatdate


def main() -> None:
    payload = json.load(sys.stdin)
    sender = os.environ["SMTP_EMAIL_FROM"]
    user = os.environ["SMTP_EMAIL_USER"]
    password = os.environ["SMTP_EMAIL_PASS"]
    host = os.environ.get("SMTP_HOST", "smtp.qq.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    recipient = str(payload["to"])
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = str(payload["subject"])
    message["Date"] = formatdate(localtime=True)
    token = hashlib.sha256(str(payload["message_id"]).encode()).hexdigest()[:32]
    message["Message-ID"] = f"<codex-reset.{token}@{host}>"
    message["Auto-Submitted"] = "auto-generated"
    message.set_content(str(payload["text"]))
    message.add_alternative(str(payload["html"]), subtype="html")
    with smtplib.SMTP_SSL(
        host,
        port,
        timeout=20,
        context=ssl.create_default_context(),
    ) as smtp:
        smtp.login(user, password)
        refused = smtp.send_message(message)
        if refused:
            raise RuntimeError("SMTP recipient rejected")


if __name__ == "__main__":
    main()
