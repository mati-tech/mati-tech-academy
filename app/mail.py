"""Outgoing email (password resets). Only active when SMTP_HOST is set."""
from __future__ import annotations

import logging
import smtplib
import ssl
from email.message import EmailMessage

from . import config

log = logging.getLogger("academy.mail")


def enabled() -> bool:
    return bool(config.SMTP_HOST and config.SMTP_FROM and config.PUBLIC_URL)


def send(to: str, subject: str, text: str) -> bool:
    if not enabled():
        return False
    msg = EmailMessage()
    msg["From"] = config.SMTP_FROM
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    try:
        ctx = ssl.create_default_context()
        if config.SMTP_SSL:
            server = smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, context=ctx, timeout=15)
        else:
            server = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15)
            server.starttls(context=ctx)
        with server:
            if config.SMTP_USER:
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except (OSError, smtplib.SMTPException) as e:   # never let a mail problem break the request
        log.warning("Could not send email to %s: %s", to, e)
        return False
