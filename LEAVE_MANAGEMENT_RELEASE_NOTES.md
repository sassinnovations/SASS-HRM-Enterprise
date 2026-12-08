# SASS HRM Enterprise: Leave management update

Open **Compensation → Leave management**. Use the status, category and start-date filters to find requests. **View available leave categories and rules** shows the active allowances and limits.

## Requests
- Employees can edit or cancel their own pending requests. HR administrators can edit pending requests with an audit reason. A saved edit still needs approval. A manager can review their team’s requests as before.
- The owner or an HR administrator can permanently delete a pending or cancelled request with a reason. Approved and rejected requests and requests with dependent records are protected. Cancel instead if you want to keep the request in history.
- New or rescheduled requests must follow the configured category, notice period and duration. When an existing request has not changed dates or category, its reason can still be edited even if HR has changed or archived its category.
- Existing approved requests and balances are not rewritten by the upgrade. Existing pending requests can still be decided when their category is archived. Reducing a category's allowance below already approved usage for the current year is blocked.

## Leave settings (HR administrator)
- Add a suggested or custom category. Edit its description, annual allowance, max calendar days per request (1–365), and minimum calendar days’ notice (0–365). Leave spanning two calendar years still needs separate requests. The upgrade preserves the previous defaults of 30 days per request and no advance notice.
- Archive or restore categories. Archived categories cannot be used for new requests, including in the AI Assistant.
- Rename only unused categories. Permanently delete only archived categories without history, after supplying a reason.
- These settings do not implement accrual, payroll changes, working-day or half-day calculation, carryover, or jurisdiction-specific eligibility.

## Upgrade
This full source ZIP includes the earlier worldwide time-zone and leave-category updates. Back up your project and database, extract separately, merge while keeping your existing `.env` files and MySQL volume, then rebuild the API and frontend with your normal launcher. The API automatically adds four fields to existing category records at startup without changing allowances. MySQL schema migration requires the normal database permissions. Do not rerun first-time setup or reset the database.

The build, isolated API flows, legacy SQLite upgrade and MySQL schema/migration checks were exercised. A live MySQL upgrade or browser click-through was not verified.
