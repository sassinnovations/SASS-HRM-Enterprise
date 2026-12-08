# SASS HRM Enterprise: My Account Security controls

This cumulative package builds on My Requests & Shortcuts Controls. It adds no database migration and keeps the existing session lifetime, password rules and account permissions.

- **Session controls** shows when the current authenticated session expires, in the time zone selected for sign-in history. It is not a list of active sessions, and a session can end earlier if revoked. The API returns only the authenticated session's expiration and marks the response private and non-cacheable. It never returns the token itself in this view.
- **Change password** and **Sign out all sessions** cannot be run at the same time from the same page. Both still sign out all sessions when successful.
- Sign-in history and Administrator Sign-in Review distinguish loading, errors and genuinely empty results. You can retry a failed activity request. Administrator Review no longer shows a previous filter's results when the filter changes.
- Sign-in display settings have a **Discard display changes** button. Changing these preferences does not change session duration, sign-in retention or CSV time zone. Sign-in CSV exports remain in UTC.

## Staging checks

Use a disposable account and a separate database. Do not reset live MySQL volumes.

1. Sign in and confirm **This session expires** appears under Session controls. Change only the display time zone and verify the timestamp displays in the selected zone without changing the session expiration or UTC report.
2. Test with two signed-in browser contexts on the same synthetic account. Sign out all sessions in one, then refresh the other. Both must require sign-in.
3. Verify the exact timestamp is absent from Administrator Sign-in Review. Simulate a failed activity read and verify **Retry sign-in activity** restores it without saving or discarding display edits.

Automated checks: `python scripts/test-consolidation.py --jobs 8`, `node tests/security_controls_review.mjs`, and `npm run build` in `web`. Browser and live MySQL behavior are not covered by these checks.
