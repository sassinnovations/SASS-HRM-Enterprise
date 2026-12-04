# Employee documents layout update

Open **Employee Services → Employee documents**. The register now groups the
search, filters and collapsible **Employee documents view settings** in one
padded toolbar. The toolbar fits one row on wide screens, uses two columns
on medium screens, and stacks on phones. The page header groups Register
document (for HR administrators) and Open Secure Document Vault.

Empty registers now show a compact message instead of empty table headers.
Loading, failure, no records, and no matching records are distinct. Verification
and expiry controls appear when document metadata exists. The stray raw zero
was also fixed in the shared table component.

This is a frontend adjustment. The register, review history, effective
permissions, data, and vault are unchanged. There is no new database migration
over the All Module Settings release. Rebuild the frontend normally after
updating; keep any existing configuration and database.

Validation: the production frontend build, rendered markup and responsive
stylesheet checks, route checks, and isolated Employee Services API tests
passed. The layout was not tested on the user's Windows installation.
