#!/usr/bin/env python3
"""Configure SASS HRM Phase 67 SMTP on the user's own computer.

Place in the extracted SASS-HRM-Enterprise-main directory and run:
    python CONFIGURE_SASS_HRM_SMTP.py

No external packages are required. A real existing server/.env is required.
Only SMTP settings and PUBLIC_APP_URL are changed; no database is contacted.
The SMTP secret is prompted without echo and is never printed or logged.
"""
from __future__ import annotations

import argparse
import getpass
import ipaddress
import os
from pathlib import Path
import re
import stat
import tempfile
from urllib.parse import urlsplit
import warnings
from email.message import EmailMessage

KEYS = ("SMTP_HOST", "SMTP_PORT", "SMTP_USE_SSL", "SMTP_USER", "SMTP_PASSWORD",
        "SMTP_FROM", "SMTP_TIMEOUT_SECONDS", "PUBLIC_APP_URL")
LINE = re.compile(r"^[ \t]*([A-Za-z_][A-Za-z0-9_]*)[ \t]*=(.*)$")
HOST_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\Z")


def quote_value(value):
    # Deliberately support a common, portable single-line env-file format.
    # Avoid ambiguities between Windows python-dotenv and Docker Compose.
    if any(ord(c) < 32 or ord(c) == 127 for c in value) or any(x in value for x in ("'", "\\", "${")):
        raise ValueError("Use a single-line SMTP app password/value without apostrophes, backslashes or ${. "
                         "Ask your mail administrator for a compatible credential; no settings were written.")
    return "'" + value + "'"


def validate_host(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        name = host.rstrip(".")
        return bool(name and len(name) <= 253 and all(HOST_LABEL.fullmatch(part) for part in name.split(".")))


def validate_sender(sender):
    try:
        message = EmailMessage()
        message["From"] = sender
        header = message["From"]
        return not header.defects and len(header.addresses) == 1 and bool(header.addresses[0].domain)
    except (ValueError, TypeError):
        return False


def validate_url(value):
    try:
        parsed = urlsplit(value)
        return (bool(parsed.hostname) and parsed.username is None and parsed.password is None
                and not any(c.isspace() for c in value) and "?" not in value and "#" not in value
                and (parsed.port is None or parsed.port > 0)
                and (parsed.scheme == "https" or value == "http://localhost:5173"))
    except ValueError:
        return False


def read_lines(raw):
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    # Keep line endings and every unrelated setting exactly as received.
    lines = re.findall(r"[^\n]*\n|[^\n]+\Z", text)
    for line in lines:
        body = line.rstrip("\r\n")
        if not body.strip() or body.lstrip().startswith("#"):
            continue
        match = LINE.fullmatch(body)
        if not match:
            raise ValueError("The existing .env uses unsupported syntax or a multiline setting. "
                             "No changes were made; configure SMTP manually.")
        value = match.group(2).lstrip()
        if value.startswith(("'", '"')):
            delim = value[0]
            if not re.fullmatch(re.escape(delim) + r"(?:\\.|[^\\"
                                + re.escape(delim) + r"])*" + re.escape(delim)
                                + r"(?:[ \t]*(?:#.*)?)", value):
                raise ValueError("An existing .env value appears multiline or invalid. "
                                 "No changes were made; configure SMTP manually.")
    return bom, lines


def existing_value(raw, key):
    _, lines = read_lines(raw)
    value = ""
    for line in lines:
        match = LINE.fullmatch(line.rstrip("\r\n"))
        if match and match.group(1) == key:
            value = match.group(2).strip()
            if value.startswith(("'", '"')) and value.endswith(value[0]):
                value = value[1:-1]
            else:
                value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
    return value


def update_env(raw, settings):
    if set(settings) != set(KEYS):
        raise ValueError("Only the complete SMTP configuration can be changed.")
    entries = {key: f"{key}={quote_value(settings[key])}" for key in KEYS}
    bom, lines = read_lines(raw)
    eol = "\r\n" if b"\r\n" in raw else "\n"
    output = []
    seen = set()
    for line in lines:
        body = line.rstrip("\r\n")
        ending = line[len(body):]
        match = LINE.fullmatch(body)
        key = match.group(1) if match else None
        if key not in entries:
            output.append(line)
        elif key not in seen:
            output.append(entries[key] + ending)
            seen.add(key)
        # Remove additional definitions of a managed key to avoid precedence ambiguity.
    missing = [key for key in KEYS if key not in seen]
    if missing:
        if output and not output[-1].endswith("\n"):
            output.append(eol)
        output.extend(entries[key] + eol for key in missing)
    return (b"\xef\xbb\xbf" if bom else b"") + "".join(output).encode("utf-8")


def save_atomic(path, original, updated):
    if path.is_symlink() or path.read_bytes() != original:
        raise ValueError("The configuration changed while you were entering details. Run setup again.")
    fd, tmp_name = tempfile.mkstemp(prefix=".smtp-config-", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(updated)
            file.flush()
            os.fsync(file.fileno())
        if os.name != "nt":
            tmp.chmod(stat.S_IMODE(path.stat().st_mode) & 0o600)
        if path.is_symlink() or path.read_bytes() != original:
            raise ValueError("The configuration changed while you were entering details. Run setup again.")
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def prompt(label, default=None):
    value = input(f"{label}" + (f" [{default}]" if default else "") + ": ").strip()
    return value or (default or "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    root = args.project_dir.resolve()
    env = root / "server" / ".env"
    if not (root / "server" / "identity_mail.py").is_file() or not (root / "docker-compose.full.yml").is_file():
        raise ValueError("Place this script in the SASS HRM project folder containing server/ and "
                         "docker-compose.full.yml, or supply --project-dir.")
    if not env.is_file() or env.is_symlink():
        raise ValueError("Existing server/.env is missing or is a link. Restore your original environment "
                         "configuration first. Do not reset or create a new database.")
    original = env.read_bytes()
    read_lines(original)
    # Fail on a fresh placeholder rather than accidentally creating a new deployment.
    for key in ("MYSQL_DATABASE", "MYSQL_USER", "MYSQL_PASSWORD", "JWT_SECRET"):
        value = existing_value(original, key)
        if not value or value.startswith(("GENERATED_", "REPLACE_", "CHANGE_ME")):
            raise ValueError("Your existing local environment is incomplete. Restore the existing .env first.")
    print("\nSASS HRM ENTERPRISE - Custom Company SMTP Setup")
    print("Enter the SMTP details provided by your company mail administrator.")
    print("This tool updates only the SMTP settings and PUBLIC_APP_URL; it never changes MySQL credentials.")
    default_host = existing_value(original, "SMTP_HOST")
    host = prompt("SMTP server hostname (no https://)", default_host)
    if not validate_host(host):
        raise ValueError("Invalid SMTP hostname. Enter the actual mail submission host supplied by IT.")
    port = prompt("SMTP port (587 STARTTLS or 465 implicit TLS)",
                  existing_value(original, "SMTP_PORT") or "587")
    if not port.isascii() or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise ValueError("Invalid SMTP port.")
    port = str(int(port))
    tls = prompt("TLS mode (1 = implicit TLS, 0 = STARTTLS)", "1" if port == "465" else "0")
    if tls not in ("0", "1"):
        raise ValueError("Choose 1 or 0. Unencrypted SMTP is not supported.")
    username = prompt("Authorized SMTP username", existing_value(original, "SMTP_USER") or "hr@sassinnovations.com")
    if not username or any(c.isspace() for c in username):
        raise ValueError("Invalid SMTP username.")
    sender = prompt("Authorized sender address or From header", f"SASS HRM <{username}>")
    if not validate_sender(sender):
        raise ValueError("Invalid sender. Use the authorized mailbox address.")
    old_url = existing_value(original, "PUBLIC_APP_URL").rstrip("/")
    url = prompt("Employee-facing HRM URL", old_url if validate_url(old_url) else "http://localhost:5173").rstrip("/")
    if not validate_url(url):
        raise ValueError("Use the actual HTTPS HRM website URL or http://localhost:5173 for local testing.")
    if url == "http://localhost:5173":
        print("WARNING: localhost invitation links work on the same computer only. "
              "Use the reachable HTTPS HRM URL for employees.")
    timeout = prompt("SMTP timeout in seconds (5-60)", existing_value(original, "SMTP_TIMEOUT_SECONDS") or "30")
    if not timeout.isascii() or not timeout.isdigit() or not 5 <= int(timeout) <= 60:
        raise ValueError("Invalid timeout.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        password = getpass.getpass("SMTP password or app password (hidden): ")
    if not password:
        raise ValueError("SMTP password is required.")
    settings = dict(zip(KEYS, (host, port, tls, username, password, sender, str(int(timeout)), url)))
    updated = update_env(original, settings)
    print("\nReady to update only SMTP_* and PUBLIC_APP_URL in server/.env.")
    print(f"SMTP host: {host}:{port} | Transport: {'implicit TLS' if tls == '1' else 'STARTTLS'}")
    if prompt("Save configuration? Type YES") != "YES":
        print("Cancelled. No files changed.")
        return 1
    save_atomic(env, original, updated)
    print("\nDONE: SMTP settings saved. Password was not printed. No database was contacted.")
    print("From the project folder, recreate only the full-stack Docker API container:")
    print("  docker compose -f docker-compose.full.yml up -d --no-deps --force-recreate api")
    print("For separate local development servers, restart the backend instead.")
    print("Then sign in and open Company setup & import > Email Server (SMTP) > Send test email to my account.")
    print("Confirm receipt in the administrator inbox. Actual mail delivery is not verified by this script.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, UnicodeError, getpass.GetPassWarning, EOFError, KeyboardInterrupt) as exc:
        # Avoid printing exceptions potentially carrying credential bytes or config contents.
        if isinstance(exc, (ValueError,)) and not isinstance(exc, UnicodeError):
            print("Setup stopped:", str(exc))
        else:
            print("Setup stopped. Check the project path, environment encoding, permissions and terminal. "
                  "No SMTP credentials were printed.")
        raise SystemExit(1)
