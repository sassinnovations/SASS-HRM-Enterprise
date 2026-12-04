"""Shared SMTP configuration and delivery for account invitation and recovery mail."""
from dataclasses import dataclass, field
from email.message import EmailMessage
import os
import smtplib
import ssl
from urllib.parse import urlsplit


class IdentityMailConfigurationError(RuntimeError):
    pass


class IdentityMailDeliveryError(RuntimeError):
    pass


@dataclass(frozen=True)
class IdentityMailConfig:
    host: str
    port: int
    username: str
    password: str = field(repr=False)
    sender: str
    app_url: str


def identity_mail_config() -> IdentityMailConfig:
    host = os.getenv('SMTP_HOST', '').strip()
    username = os.getenv('SMTP_USER', '').strip()
    password = os.getenv('SMTP_PASSWORD', '')
    sender = os.getenv('SMTP_FROM', '').strip()
    origin = os.getenv('PUBLIC_APP_URL', '').strip().rstrip('/')
    try:
        url = urlsplit(origin)
        port = int(os.getenv('SMTP_PORT', '587').strip() or '587')
        valid_url = (bool(url.hostname) and url.username is None and url.password is None
                     and '?' not in origin and '#' not in origin and not any(c.isspace() for c in origin)
                     and (url.port is None or url.port > 0)
                     and (url.scheme == 'https' or origin == 'http://localhost:5173'))
        sender_header = EmailMessage()
        sender_header['From'] = sender
        valid_sender = (not sender_header['From'].defects
                        and len(sender_header['From'].addresses) == 1
                        and bool(sender_header['From'].addresses[0].domain))
    except (ValueError, TypeError):
        valid_url = valid_sender = False
        port = 0
    if not (host and not any(c.isspace() for c in host) and username and password and valid_sender
            and valid_url and 1 <= port <= 65535):
        raise IdentityMailConfigurationError('Account email configuration is incomplete or invalid')
    return IdentityMailConfig(host, port, username, password, sender, origin)


def identity_mail_is_configured() -> bool:
    try:
        identity_mail_config()
    except IdentityMailConfigurationError:
        return False
    return True


def send_identity_email(config: IdentityMailConfig, destination: str, subject: str, body: str):
    try:
        message = EmailMessage()
        message['From'] = config.sender
        message['To'] = destination
        message['Subject'] = subject
        message.set_content(body)
        with smtplib.SMTP(config.host, config.port, timeout=10) as smtp:
            smtp.ehlo()
            smtp.starttls(context=ssl.create_default_context())
            smtp.ehlo()
            smtp.login(config.username, config.password)
            if smtp.send_message(message):
                raise IdentityMailDeliveryError('The SMTP server rejected the recipient')
    except (OSError, smtplib.SMTPException, ValueError) as exc:
        raise IdentityMailDeliveryError('Account email could not be delivered') from exc
