"""Shared SMTP configuration and delivery for account invitation and recovery mail."""
from dataclasses import dataclass, field
from email.message import EmailMessage
from email.utils import parseaddr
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
    use_ssl: bool = False
    timeout_seconds: int = 15


def _truthy(value: str) -> bool:
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


def identity_mail_config() -> IdentityMailConfig:
    host = os.getenv('SMTP_HOST', '').strip()
    username = os.getenv('SMTP_USER', '').strip()
    password = os.getenv('SMTP_PASSWORD', '')
    sender = os.getenv('SMTP_FROM', '').strip()
    origin = os.getenv('PUBLIC_APP_URL', '').strip().rstrip('/')
    use_ssl_env = os.getenv('SMTP_USE_SSL', '').strip()
    try:
        url = urlsplit(origin)
        port = int(os.getenv('SMTP_PORT', '587').strip() or '587')
        timeout_seconds = int(os.getenv('SMTP_TIMEOUT_SECONDS', '15').strip() or '15')
        # Port 465 defaults to implicit TLS; 587 uses STARTTLS unless SMTP_USE_SSL=1.
        use_ssl = _truthy(use_ssl_env) if use_ssl_env else port == 465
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
        use_ssl = False
        timeout_seconds = 0
    if not (host and not any(c.isspace() for c in host) and username and password and valid_sender
            and valid_url and 1 <= port <= 65535 and 5 <= timeout_seconds <= 60):
        raise IdentityMailConfigurationError('Account email configuration is incomplete or invalid')
    return IdentityMailConfig(host, port, username, password, sender, origin, use_ssl, timeout_seconds)


def identity_mail_is_configured() -> bool:
    try:
        identity_mail_config()
    except IdentityMailConfigurationError:
        return False
    return True


def identity_mail_public_status() -> dict:
    """Safe status for administrators. Never includes passwords or tokens."""
    try:
        config = identity_mail_config()
    except IdentityMailConfigurationError:
        config = None
    configured = config is not None
    host = os.getenv('SMTP_HOST', '').strip()
    sender = os.getenv('SMTP_FROM', '').strip()
    origin = os.getenv('PUBLIC_APP_URL', '').strip().rstrip('/')
    port_raw = os.getenv('SMTP_PORT', '587').strip() or '587'
    use_ssl_env = os.getenv('SMTP_USE_SSL', '').strip()
    try:
        port = int(port_raw)
    except ValueError:
        port = None
    use_ssl = _truthy(use_ssl_env) if use_ssl_env else port == 465
    missing = [name for name, value in (
        ('SMTP_HOST', host),
        ('SMTP_USER', os.getenv('SMTP_USER', '').strip()),
        ('SMTP_PASSWORD', os.getenv('SMTP_PASSWORD', '')),
        ('SMTP_FROM', sender),
        ('PUBLIC_APP_URL', origin),
    ) if not value]
    if port is None or not (1 <= (port or 0) <= 65535):
        missing.append('SMTP_PORT')
    return {
        'configured': configured,
        'host': config.host if config else None,
        'port': config.port if config else None,
        'sender': config.sender if config else None,
        'public_app_url': config.app_url if config else None,
        'transport': 'ssl' if use_ssl else 'starttls',
        'missing': missing,
        'hint': ('Configuration is valid. Send a test to verify SMTP delivery.'
                 if configured else
                 'Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM and PUBLIC_APP_URL in server/.env, then restart the API.'),
    }


def send_identity_email(config: IdentityMailConfig, destination: str, subject: str, body: str):
    address = parseaddr(destination)[1].strip()
    if not address or '@' not in address or any(c.isspace() for c in address) or address != destination.strip():
        raise IdentityMailDeliveryError('Account email destination is invalid')
    try:
        message = EmailMessage()
        message['From'] = config.sender
        message['To'] = address
        message['Subject'] = subject
        message.set_content(body)
        context = ssl.create_default_context()
        if config.use_ssl:
            with smtplib.SMTP_SSL(config.host, config.port, timeout=config.timeout_seconds, context=context) as smtp:
                smtp.ehlo()
                smtp.login(config.username, config.password)
                if smtp.send_message(message):
                    raise IdentityMailDeliveryError('The SMTP server rejected the recipient')
        else:
            with smtplib.SMTP(config.host, config.port, timeout=config.timeout_seconds) as smtp:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()
                smtp.login(config.username, config.password)
                if smtp.send_message(message):
                    raise IdentityMailDeliveryError('The SMTP server rejected the recipient')
    except IdentityMailDeliveryError:
        raise
    except (OSError, smtplib.SMTPException, ValueError) as exc:
        raise IdentityMailDeliveryError('Account email could not be delivered') from exc
