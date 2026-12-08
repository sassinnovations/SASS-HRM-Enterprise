# SASS HRM Enterprise: all-module settings and workflow review

Open **Settings → Modules & settings directory**, or **Administration settings
center → Modules & settings directory** if you are an administrator. Use the
directory to find the original setting or workflow rather than a second copy of
it. The six sections and 71 primary modules follow the sidebar. The legacy
Helpdesk URL still opens HR Service Center; Candidate Search and Interview
scheduling remain available from Recruitment Workspace.

### What changed across the six sections

| Section | Changes |
|---|---|
| Workspace | Search matches feature names and control descriptions. Retry only failed shared data sources without reloading the page. Invalid responses are not mistaken for empty records. |
| People Management | The directory and sidebar use the same access checks as direct links. Shared data discarded after access is denied is not displayed from cache. |
| Talent Management | HR Service Center prevents duplicate sends while a case action is still saving. Offboarding review actions follow the existing sequence. |
| Compensation | Expense approval and rejection request a review reason. A claim cannot be reviewed twice after its pending status is changed. The workflow does not send a payment. |
| Culture | The performance goal form offers only the signed-in employee or eligible reporting relationships. Existing server checks remain authoritative. |
| Employee Services | Requests in Approval inbox require confirmation. Your own leave and expenses are omitted from your review queue. An offboarding request must be marked under review before approval. The six saved view settings from the Employee Services release are retained. |

The common workflow submit handler ignores duplicate submissions already in
flight and does not update a new session using a previous session's result.
Temporary data failures can retain a last known working view with a visible
warning; permission failures clear the affected data. This does not create new
approval roles, finance policies, or edit/delete controls for read-only
records such as audit events and historical payslips.

### Install and test

This update does not add a new migration. The full MySQL bundle retains the
same 289 tables and includes the previous additive migration 30 for
Employee Services view settings. If you are upgrading an older copy, verify a
backup and test on a separate copy before using the existing upgrade
instructions. Do not apply fresh-install SQL to an existing database.

Tests for this release use a disposable SQLite database and offline MySQL
schema checks. The production frontend build and rendered UI checks exercise
the packaged code, not a live browser or a live company database.

### Primary module index

#### Workspace

| Module | Where to find its controls |
| --- | --- |
| Overview | View workspace summaries and launch the original modules. |
| Action center | Review alerts and pending actions. Administrators manage the shared notice in Workflow settings. |
| Global HR search | Search records allowed for your role. Use a result to open its original module. |
| Workflow reminders | View or manage reminders; administrators configure shared reminder windows in Workflow settings. |
| Team leave planner | Open Coverage settings for planner defaults, reminders and availability controls. |
| My requests & shortcuts | Open History settings, Drafts or Shortcuts to manage your personal workspace. |
| Notification inbox | Open Inbox settings for notification display, reminder defaults and saved views. |
| My profile | Update your profile and submit official work detail changes where allowed. |
| My calendar | Open Calendar settings to manage personal views, categories and export defaults. |
| My account security | Manage password, sessions, sign-in history and security checklist defaults. |

#### People Management

| Module | Where to find its controls |
| --- | --- |
| HR data quality center | Review data quality issues, import history and controls for reviewing corrections. |
| Excel & module data center | Find module templates, import previews and exports where supported. |
| Workflow settings | Edit organization-wide reminder settings and Action center notice. |
| Employee HRIS | Search and sort by employee code; authorized administrators can add and edit HR records. |
| Organization chart | Review reporting lines. Update managers in Employee HRIS. |
| Skills & competencies | Manage catalog skills and update your own proficiency records. |
| Private contact profile | Manage your private contact and emergency details. |
| Profile management | Review employee profile requests and official detail changes. |
| Policy acknowledgements | Read and acknowledge published policies. Administrators can review coverage. |
| Account provisioning | Manage access roles, invitations, accounts, passwords and sessions. |
| Company setup & import | Validate HRIS files, check database readiness and review import settings. |
| Organization settings | Manage company details, worldwide IANA time zones, preferences and offices. |
| Administration settings center | Review system configuration, database readiness and related settings. |
| Talent & service settings | Manage organization-wide hiring, employee services and review guidance. |
| Organization | Manage departments, holidays and announcements where authorized. |
| Policies & handbook | Read published policies. Administrators can publish or edit policy content. |
| Reports & analytics | Review authorized workforce reports and export department totals. |
| Audit trail | Read audit history. Existing records cannot be edited from this page. |
| HR operations center | Review data quality and operational checks. Follow findings to the relevant module. |
| Developer console | Authorized diagnostics and database verification; not an employee-data editor. |
| Account sign-in review | Review sign-in events and operational security settings where authorized. |

#### Talent Management

| Module | Where to find its controls |
| --- | --- |
| Recruitment Workspace | Use Stage settings to configure pipeline stages. Find candidates, job descriptions and interviews inside Recruitment Workspace. |
| Onboarding | Assign or complete onboarding tasks using your existing permissions. |
| HR Service Center | Manage support tickets and employee service requests in the combined queue. |
| Offboarding | Submit exit requests or review existing requests as authorized. |
| HR tasks | Assign or update HR tasks and track progress. |
| HR task templates | Open the template manager for reusable task definitions. |

#### Compensation

| Module | Where to find its controls |
| --- | --- |
| Time & attendance | Check in or out, download your attendance report and manage permitted capture options. |
| Attendance corrections | Request attendance corrections or review direct reports where permitted. |
| Shifts & schedules | Manage shift definitions and assignments where authorized. |
| Project timesheets | Submit time entries and review permitted project timesheets. |
| Leave management | Manage leave requests, categories and entitlements. Date rules use Organization settings. |
| Payroll workbench | Review and process pay runs with the controls and approvals on this page. |
| Compensation settings | Organization-wide compensation guidance. Rules for individual workflows live in their modules. |
| Payslip archive | Read historical payslips. Pay-run changes belong in Payroll workbench. |
| Tax calculator · Global | Enter calculation inputs. This estimator does not change payroll or employee tax records. |
| Expenses & claims | Submit and track claims. Administrators manage limits, categories and receipts in Expense policy settings. |
| Benefits & programs | Manage plan and enrollment workflows where authorized. |

#### Culture

| Module | Where to find its controls |
| --- | --- |
| Work arrangement requests | Submit or review work arrangement requests. |
| Performance & goals | Track goals and performance reviews within your reporting scope. |
| Performance review cycles | Manage authorized review cycles and their dates. |
| Employee appraisals | Complete or review appraisals in the permitted workflow. |
| 1:1 check-ins | Record and review one-to-one check-ins in your scope. |
| Individual development plans | Manage development plans and milestones where permitted. |
| Manager feedback requests | Request, respond to or track permitted feedback. |
| Performance action tracker | Assign and track performance follow-up actions where authorized. |
| Review cycle progress | Read cycle progress. Make review changes in the original appraisal module. |
| Performance evidence portfolio | Add or review evidence attached to the permitted performance workflow. |
| Goal check-in journal | Record goal check-ins and view related progress history. |
| Learning & training | Browse course offerings, enroll and review training verification. |
| Career development | Manage career development activities and milestones where authorized. |
| Employee Voice | Create or review employee voice cases within the existing confidentiality rules. |
| Discipline & conduct | Review authorized conduct cases and responses. |
| Recognition wall | Recognize colleagues and engage with existing awards. |
| Employee pulse | Participate in employee surveys and review results where available. |

#### Employee Services

| Module | Where to find its controls |
| --- | --- |
| Asset management | Open Asset management view settings for default status or warranty order; HR manages custody and records. |
| Products | Product settings manages shared categories and default status. Product view settings saves personal filters. |
| Projects | Project settings manages shared categories and default status. Project view settings saves personal filters. |
| Employee documents | Open Employee documents view settings for document type, review status and sort order. |
| Secure document vault | Open Secure document vault view settings for file list and upload defaults; encryption and scanning stay enforced. |
| Approval inbox | Open Approval inbox view settings for request type and date order; review permitted requests here. |
