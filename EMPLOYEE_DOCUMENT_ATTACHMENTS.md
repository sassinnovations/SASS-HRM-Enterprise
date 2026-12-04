# Employee document attachments

Go to **Employee Services → Employee documents → Register document** as an HR administrator. Choose the employee, enter the title and type, and select a **Document file**. A file is optional. Select **Register document** to save. If an upload is rejected, the form keeps your entries and reports the reason; nothing is registered until the request succeeds.

- Attach one file up to 5 MiB. Supported: PDF, Word (.docx), Excel (.xlsx), PowerPoint (.pptx), OpenDocument (.odt, .ods, .odp), UTF-8 TXT and CSV, PNG and JPEG. Convert legacy binary Office formats to their modern equivalents or PDF. Executables, generic archives and protected or macro-enabled Office files are not supported.
- The **Attachment** column shows the filename and a **Download** button only for entries with an attachment. The employee and HR administrators can download it; reporting managers do not gain access to their reports' files. Downloads are served as attachments, not previews.
- Editing title or type keeps the file and follows the existing review reset rules. Confirmed deletion removes the attached file from the active database and the entry from the active register, while preserving audit and review history. Backups made before deletion can still contain the encrypted attachment. Files stored separately in the Secure Document Vault are not affected.
- Uploads use the existing vault settings: configure a dedicated `VAULT_FERNET_KEY` and reachable ClamAV (`VAULT_AV_HOST`, `VAULT_AV_PORT`) in the server environment. No file is stored if scanning fails or the key is not valid. Existing downloads require the original encryption key, not a running scanner. Preserve and back up the key separately from database backups. Never regenerate it on an existing installation without a managed migration. **Upload settings & readiness** shows configuration status for the register.

## Update an existing install

Back up MySQL first and test the upgrade on a separate copy. The full updated schema includes `database/31_DOCUMENT_ATTACHMENTS_ADD_ONLY.sql`, which creates one table without rewriting existing documents or vault files. Use the [guarded upgrade procedure](DATABASE_PROVISIONING_CONTROLS.md) or have the database administrator apply the add-only SQL to the existing schema, then update both the backend and frontend. Do not apply fresh-install SQL to a live database or reset the MySQL volume. Hosted request limits may be lower than the app's limit.

## Verification included

`server/document_attachments_test.py` exercises the real registration and download endpoints with isolated data and a simulated scanner, including unauthorized access, scanner/key failures, invalid files and encrypted persistence. `tests/document_attachment_ui.mjs` checks the rendered picker and frontend validation. Live MySQL, actual ClamAV and deployed browser behavior still need verification on the target installation.
