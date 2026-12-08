# SASS HRM Enterprise frontend layout update

This update applies the same page and section spacing in the shared frontend.
The white and blue theme, navigation, and sign-in screens are retained.

## Visible changes

- Shared section headings and bodies use aligned gutters and one consistent
  divider. Nested filter and form controls no longer start at the outer border.
- Shared tables keep wide data within their own horizontal scroll area. Empty
  tables show a compact message without empty headers or a stray zero. Populated
  tables still support sorting, pagination, and the original actions.
- Employee HRIS, Office locations, Leave requests and Leave settings use
  narrower, aligned filters, stacked at narrow screen widths. Leave balances
  no longer stretch a single year selector across the entire panel.
- Company setup cards follow their content height. Setup and upload links
  use flatter divided rows instead of a stack of individual boxes.
- Employee documents retains its grouped search, filter, and view-settings
  toolbar without a second layer of side padding.
- Header actions wrap on smaller screens and the sign-in form stays within
  its column.

There is no backend or MySQL migration for this layout update. Rebuild the
frontend using your usual launcher. Keep existing configuration and data.
The build, rendered-layout checks, and route regressions do not replace a
browser check on the Windows installation.
