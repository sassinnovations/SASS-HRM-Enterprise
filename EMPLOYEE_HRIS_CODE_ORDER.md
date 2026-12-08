# Employee HRIS: employee-code order

**Employee HRIS → All employees** now shows **Employee code** as the first column and starts in ascending employee-code order. Codes use natural numeric order (for example, `SASS2` before `SASS10`). Click **Employee code** to reverse the order, or select another column. Sorting applies to the complete filtered list before pagination. Employee data and editing permissions are unchanged.

The HRIS **Account access** table also labels permanently deleted sign-ins and no longer offers invite or reactivation actions for them. The employee record still appears in **All employees**.

This is a frontend-only update on top of the Account Provisioning release. It adds no further database changes. To rerun the focused rendering test after installing the web dependencies, use `node tests/employee_hris_code_order.mjs`.
