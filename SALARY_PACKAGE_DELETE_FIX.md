# Salary package deletion fix

The previous API refused to remove salary packages whenever any monthly adjustment existed, even when those adjustments belonged to a locked published run. The updated HR-only delete form explicitly opts into retaining adjustments. Existing employee profiles, monthly adjustments, draft snapshots and published payslips remain unchanged. New runs use the current roster and salary packages; review retained adjustments before recreating the package. Existing version checks and audit recording remain. Legacy callers that do not opt in still receive a conflict when adjustments exist.

Use Configured salary packages > Delete > enter a reason (8 or more characters) > Confirm delete salary package. Rebuild both frontend and backend. Preserve existing environment settings and MySQL volumes.

Verified: payroll_delete_test.py (expanded published and draft snapshot preservation cases), payroll_package_version_test.py, payroll_documents_test.py, payroll_recalculation_safety_test.py (isolated SQLite); modified TSX syntax transpilation. Not verified: live MySQL, full frontend build, deployed browser. No schema changes. No historical verification folders reintroduced.
