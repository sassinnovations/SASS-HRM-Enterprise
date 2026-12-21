# Email server (SMTP) setup

SASS HRM sends employee **activation invitations** and **password-reset** messages through your organization’s SMTP provider. The application does not host a mail server.

## Configure

### Railway (backend + MySQL)

When the API and database run on Railway, set these on the **API / backend service** (Variables), not only in a local `server/.env`:

| Variable | Value |
| --- | --- |
| `DB_ENGINE` | `mysql` |
| `JWT_SECRET` | unique secret, 40+ characters |
| `APP_ENV` | `production` |
| `PUBLIC_APP_URL` | HTTPS frontend origin (for example `https://hrms.sassinnovations.com`) — no trailing slash |
| `CORS_ORIGINS` | same HTTPS frontend origin (comma-separated if more than one) |
| `SMTP_HOST` | provider hostname |
| `SMTP_PORT` | `587` (STARTTLS) or `465` (SSL) |
| `SMTP_USER` | SMTP username |
| `SMTP_PASSWORD` | SMTP password / app password |
| `SMTP_FROM` | `SASS HRM <noreply@your-company.example>` |
| `SMTP_USE_SSL` | optional; leave unset to auto-select from port |
| `SMTP_TIMEOUT_SECONDS` | optional; default `15` |

MySQL on Railway: prefer the plugin variables `MYSQLHOST`, `MYSQLPORT`, `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLDATABASE`. Do **not** set `MYSQL_HOST=127.0.0.1` on Railway (that overrides `MYSQLHOST`).

After saving variables, Railway redeploys the API. Then open **Company setup & import** → **Send test email to my account**.

Frontend (Vercel or similar) must use `VITE_API_URL` = the HTTPS Railway API origin **without** a trailing `/api`, and must be rebuilt after that value changes.

### Local Docker / `server/.env`

```env
PUBLIC_APP_URL=https://your-hrm-hostname
SMTP_HOST=smtp.your-provider.example
SMTP_PORT=587
SMTP_USER=hrm-mailer@your-company.example
SMTP_PASSWORD=your-app-password-or-smtp-secret
SMTP_FROM=SASS HRM <hrm-mailer@your-company.example>
# Optional:
# SMTP_USE_SSL=0
# SMTP_TIMEOUT_SECONDS=15
```

Notes:

- Port **587** uses STARTTLS by default.
- Port **465** uses implicit SSL by default. Override with `SMTP_USE_SSL=0` or `1` when needed.
- Production `PUBLIC_APP_URL` must be `https://…`. Local development may use `http://localhost:5173`.
- Docker Compose loads `server/.env` into the API container; restart the API after changes.

## Verify

1. Sign in as an HR administrator.
2. Open **Company setup & import**.
3. Confirm the **Email server (SMTP)** panel shows configured host, sender, and app URL (passwords are never shown).
4. Click **Send test email to my account** and confirm the message arrives.
5. Use **Account provisioning** to send a real invitation when ready.

CLI probe (optional, interactive):

```bash
python scripts/verify-external-services.py --smtp
```

## What is sent

| Event | Recipient | Contents |
| --- | --- | --- |
| Admin test | Signed-in administrator only | Synthetic text; no employee records |
| Account invitation | Employee work email | One-time activation token (not returned in the API JSON) |
| Password reset | Matching active account | One-time reset token; response does not reveal whether the email exists |

## Troubleshooting

- Readiness shows SMTP as not ready: one or more of host, port, user, password, sender, or `PUBLIC_APP_URL` is missing or invalid.
- Test send returns HTTP 503: the SMTP server rejected login/delivery, or TLS failed. Check provider credentials, allowed IPs, and app passwords.
- Invitations work in UI but mail is missing: confirm spam folders and that `SMTP_FROM` is allowed by the provider.
