# Official payslip logo update

The exact uploaded SASS Innovations PNG (747 x 759 pixels) replaces server/payslip_brand.png. The shared renderer uses it in monthly and annual PDF and DOCX exports, including individual and bulk downloads. Header widths were adjusted to accommodate the larger image without changing the logo aspect ratio.

Rebuild the backend image using the existing START_DOCKER_FULL.bat deployment workflow; preserve your environment configuration and MySQL volume. Existing downloaded documents remain unchanged; download again for the new logo. No schema or salary data changes are necessary.

Verification: payroll_documents_test.py passed on isolated SQLite; Word image bytes checked for individual and bulk exports; both sample PDF image pixel arrays match the original upload; all four sample pages rendered and visually reviewed. Live MySQL and deployed browser were not tested for this branding-only release.
