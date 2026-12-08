# SASS HRM Enterprise: upload audit and fixes

This full source bundle builds on the Leave Management release. It does not install itself, import examples into your database or reset existing settings.

## Where to check uploads

Sign in as an HR administrator. Open **Administration settings → Company setup, HRIS import & upload readiness → Upload settings & readiness**. The panel shows supported file types, application limits and configuration checks with links to each workflow. Its status is not a live test upload, and hosting limits can be lower. Existing role, consent and preview restrictions still apply.

| Workflow | Supported inputs | Application limits and behavior |
| --- | --- | --- |
| Employee HRIS settings and import | CSV, XLSX | 10 MiB; 1–5,000 data rows as configured. Draft worksheet/row limit now apply to column inspection without saving. Confirmed import creates inactive accounts only. |
| Candidate Search & Database | XLSX | 25 MiB and 100,000 data rows. Identical re-upload does not duplicate candidates; originals are archived. |
| JD Library in Candidate Search and Recruitment ATS | CSV, XLSX | 512 MiB and 1,000,000 data rows, subject to host limits. Use the named Job Descriptions sheet or first worksheet. See the [large-import guide](JD_MILLION_ROW_IMPORT_GUIDE.md) for the CLI alternative. |
| Excel & module data center | CSV, XLSX | 2 MiB and 500 data rows. Create-only for offices, task templates and service categories. |
| AI Knowledge Studio | CSV | 250 KB browser file limit; up to 50 articles. Validated imports are drafts, never automatically published. |
| My Profile | Static JPEG, PNG, WebP | 2 MiB and 8 MP. Server normalizes to JPEG and strips metadata. |
| Attendance evidence | JPEG, PNG, WebP | Live browser camera, explicit consent and encrypted storage; up to 2 MiB and 8 MP. Optional and off by default. |
| Secure Document Vault | PDF, PNG, JPEG, UTF-8 TXT | 2 MiB per file and 30 files per employee. Requires a valid persistent key and working ClamAV scanner. |

The older 250-record employee batch API and the Windows CLI import utilities remain separate. The Employee Documents register, receipt references, and similar fields store metadata or references, not binary attachments. The Employee Documents register now links to the encrypted vault.

## Fixes

- Employee HRIS column inspection uses the worksheet and row limit currently selected in the form. Invalid CSV is rejected, upload/processing errors are clearer, and long preview/commit work no longer runs on the API event loop. If the connection drops on commit, check import history before retrying.
- Employee HRIS and master-record confirmation tokens now bind to the filename as well as file contents. After installing this update, run a fresh preview for any uncommitted upload.
- JD imports return a clear validation error for damaged workbook structure and close parser resources. The row ceiling is unchanged. Candidate, JD and master file pickers prevent selection changes while processing and provide clearer file-limit and retry messages.
- Profile photos can be selected when a browser reports a generic MIME type; the server still validates and re-encodes the actual image. AI Knowledge Studio rejects files that are not non-empty UTF-8 CSV.
- An invalid photo-encryption key, timezone, or device setting no longer breaks the attendance methods screen. Upload stays unavailable until photo settings are valid. Existing encrypted evidence remains protected.
- The vault waits for complete, bounded scanner replies instead of assuming one TCP read returns a full response. Missing keys, unavailable scanners and unconfirmed clean scans remain fail-closed.

## Safe upgrade

Back up the existing project and MySQL database. Preserve the existing `server/.env`, vault and attendance encryption keys, and MySQL volume. Rebuild or redeploy the backend and frontend together from this package using your existing launch/deploy method. Do not rerun first-time setup or reset the database. This update adds no database migration. For optional services, see [vault setup](docs/FILE_UPLOAD_QA_AND_SETUP.md) and the attendance environment examples in `server/.env.example`. Do not send secrets in chat.

## Verification

The regression suite uses synthetic files and SQLite, with a local ClamAV protocol simulator rather than an actual antivirus engine. It covers admin/owner controls, successful uploads, invalid inputs, duplicate handling, preview binding and encrypted storage. Backend regression scripts and the TypeScript/Vite production build passed. No production installation, live MySQL transaction, physical camera, real ClamAV signatures, Railway/Vercel upload, or one-million-row load test was verified. Use the readiness page and try small synthetic files on the installed stack before handling real employee data.

Run `CHECK_FILE_UPLOAD_SETTINGS.bat` for the isolated Windows test suite or run the scripts listed in it from `server`.
