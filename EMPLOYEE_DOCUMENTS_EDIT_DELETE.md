# SASS HRM Enterprise: Employee documents edit and delete

Open **Employee Services → Employee documents → Document register**. In the **Actions** column, HR administrators can:

- **Edit:** Change the document title or type. If a value changes, the document returns to Pending for a new HR review. Earlier reviews remain in its recorded activity. The employee and original registration date cannot be changed here.
- **Delete:** Confirm removal of the named entry from the active register. It disappears for both HR and the employee, and no longer appears in the review queue. The original metadata and review events remain in the database for audit and retention. This is not a permanent purge. Audit history records the administrator and action without copying the document title or internal review notes.

Employees and managers can still read their own active entries. No one can edit, review or retrieve review details through the register for a deleted entry. This module only tracks metadata; edits and deletions do not change files in the separate Secure Document Vault.

## Upgrade and verification

This full source ZIP includes the preceding SASS HRM consolidation updates. Keep your existing configuration and MySQL volume. On startup, the backend adds the nullable `documents.deleted_at` column if an existing database does not already have it. Fresh installations include it in the normal schema. Existing records and review events are preserved. Back up MySQL and stage the upgrade first. Avoid returning to an older app build after deleting any entries: the legacy release cannot hide the newly deleted records.

The isolated regression suite exercises older-schema migration, admin-only changes, rejected unauthorized and invalid requests, review status and history, the review queue, and confirmation. Start with `CHECK_FULL_SYSTEM_AUDIT.bat` or `python scripts/test-consolidation.py`. A browser smoke script at `tests/employee_documents_browser_smoke.cjs` is provided for a disposable local stack. It requires Playwright, Chromium, an empty test database with the synthetic HR administrator and employee accounts described in the script, and the specified disposable password. Never run the smoke test on employee data.
