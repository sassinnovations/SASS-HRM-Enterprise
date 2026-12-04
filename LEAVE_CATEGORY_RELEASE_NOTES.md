# SASS HRM Enterprise: Leave categories

In **Leave management → Organization leave entitlements**, an HR administrator can select from 16 suggested names or choose **Add custom leave category**. Suggestions include Annual, Casual, Sick, Personal, Emergency, Bereavement, Family Care, Maternity, Paternity, Parental, Adoption, Marriage, Compensatory, Study, Medical, and Unpaid Leave.

1. Select a suggested category and click **Configure selected category**, or add a custom name.
2. Set the approved annual allowance in whole days. Click **Save changes**.
3. The saved category appears in **Request leave** and in the floating SASS AI Assistant’s **Assisted actions → Submit my leave request**. The existing approval flow and per-category limits apply.

Suggested names do not activate automatically and carry no preset days. Zero days means the current approval rules cannot approve a positive-duration request in that category. Choosing a label such as Unpaid Leave does not automatically change payroll, deduct pay, override eligibility or create a separate statutory policy. Confirm company policy before enabling any category. Existing categories, requests and balances are not changed. This release uses the existing leave entitlement table and adds no leave schema migration.

## Updating

This full source ZIP includes the prior worldwide time-zone update. Back up the app and database, extract separately, merge files into your project while keeping the existing `.env` files and MySQL volume, and rebuild with your usual launcher. Do not rerun setup or reset MySQL.

Verify with `python server/leave_categories_test.py`, `node tests/leave_category_suggestions_render.mjs`, and `npm run build` from `web`. The browser click-through and live MySQL were not tested for this release.
