# SASS HRM Enterprise: leave policy controls

This full source package builds on **People Controls**. It adds no schema changes and contains no production records or credentials.

## What's changed

- Under **Organization settings → Company identity**, save a recognized IANA time zone. **Leave management** uses it to decide the local date when a request is drafted and validated, including notice periods. AI-assisted requests use the same validation, including on confirmation. UTC is the fallback when the organization time zone has not been saved or is unusable. Changing the setting does not change dates already on record.
- **Leave management → My leave balances** shows approved days, current allowance, and days remaining by category. Select the current, previous, next, or any year with one of your requests. These are estimates; historical views use today's policy and do not include accruals or carryover. Pending requests do not reduce the displayed balance. Both personal assistant entry points use the same current-year balance service.
- Date filters include requests that overlap the filter period, even if they began before it.
- HR cannot lower a category's allowance below days already approved for any employee in the current or a future calendar year. The test compares each person's usage within each year, not the combined usage across years. Earlier years' approved records are preserved even if the current policy changes.

## Verify before deploying

1. Use a staging copy and back up your MySQL database. Do not delete or reset existing volumes. Upgrade frontend and backend together.
2. Set your organization's zone. As an employee, verify it appears in Leave management, open **Request leave**, and verify the initial date. Check a category's minimum notice in the form and through the assistant.
3. Seed synthetic approvals for two calendar years in staging. Select each year, including the current and next year, and confirm the balances are separated. A request spanning the selected filter start should appear.
4. As HR, try to cut an allowance below synthetic approved days in a future year. The change should be rejected and the old allowance retained.

Automated checks: run `python scripts/test-consolidation.py --jobs 8`, `node tests/leave_controls_review.mjs` (after installing frontend dependencies), and `npm run build` in `web`. Automated backend tests use isolated SQLite. They do not prove browser, SMTP, or live MySQL behavior.
