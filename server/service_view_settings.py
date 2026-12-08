"""Owner-scoped display defaults. These settings never grant access or change HR records."""
import json
from typing import Literal

from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from main import DB_ENGINE, app, current_user, db
from leave_rules import lock_clause, write_lock

Module = Literal['assets', 'products', 'projects', 'documents', 'vault', 'approvals']
DOCUMENT_TYPES = ('Contract', 'HR Form', 'Compliance', 'Certificate', 'Other')
VAULT_TYPES = ('Employment', 'Education', 'Identity', 'Payroll', 'Other')
CHOICES = {
    'assets': {'filter': ('', 'Assigned', 'Maintenance', 'Returned'), 'order': ('default', 'name', 'warranty')},
    'products': {'filter': ('', 'Active', 'Inactive'), 'order': ('newest', 'name', 'code')},
    'projects': {'filter': ('', 'Planned', 'Active', 'On Hold', 'Completed'), 'order': ('newest', 'name', 'code')},
    'documents': {'filter': ('', 'Pending', 'Verified', 'Rejected', 'Expired'),
                  'order': ('default', 'newest', 'oldest', 'name'), 'category': ('', *DOCUMENT_TYPES)},
    'vault': {'filter': ('', *VAULT_TYPES), 'order': ('newest', 'oldest', 'name'), 'category': VAULT_TYPES},
    'approvals': {'filter': ('', 'Leave', 'Expense', 'Offboarding', 'Work mode', 'Attendance'),
                  'order': ('default', 'oldest', 'newest')},
}


class Settings(BaseModel):
    model_config = ConfigDict(extra='forbid')
    filter: str = Field(max_length=32)
    order: str = Field(max_length=32)
    category: str = Field(default='', max_length=32)


class Update(BaseModel):
    model_config = ConfigDict(extra='forbid')
    settings: Settings
    expected: Settings


@app.on_event('startup')
def init_service_view_settings():
    if DB_ENGINE == 'mysql':
        return
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS employee_service_view_settings (
            employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            module TEXT NOT NULL,
            settings_json TEXT NOT NULL,
            PRIMARY KEY(employee_id,module)
        );
        """)


def defaults(module):
    return {k: CHOICES[module][k][0] if k in CHOICES[module] else '' for k in ('filter', 'order', 'category')}


def allowed(module, user):
    if module in ('products', 'projects') and user['role'] != 'admin':
        raise HTTPException(403, 'HR admin only')
    if module == 'approvals' and user['role'] not in ('admin', 'manager'):
        raise HTTPException(403, 'Manager or HR admin only')


def choices_for(module, user):
    options = CHOICES[module]
    if module == 'approvals' and user['role'] != 'admin':
        return {**options, 'filter': ('', 'Leave', 'Work mode', 'Attendance')}
    return options


def read_settings(conn, module, user):
    row = conn.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',
                       (user['id'], module)).fetchone()
    baseline = defaults(module)
    saved = json.loads(row['settings_json']) if row else {}
    # Ignore values retired by a previous release or a role change.
    return {k: saved[k] if saved.get(k) in choices_for(module, user).get(k, ('',)) else v
            for k, v in baseline.items()}


@app.get('/api/services/view-settings/{module}')
def get_view_settings(module: Module, response: Response, user=Depends(current_user)):
    response.headers['Cache-Control'] = 'no-store'
    allowed(module, user)
    with db() as conn:
        return read_settings(conn, module, user)


@app.put('/api/services/view-settings/{module}')
def put_view_settings(module: Module, body: Update, response: Response, user=Depends(current_user)):
    response.headers['Cache-Control'] = 'no-store'
    allowed(module, user)
    settings = body.settings.model_dump()
    if any(value not in choices_for(module, user).get(key, ('',)) for key, value in settings.items()):
        raise HTTPException(422, 'Choose an available setting for this module.')
    with db() as conn:
        write_lock(conn, DB_ENGINE)
        conn.execute('SELECT id FROM employees WHERE id=?' + lock_clause(DB_ENGINE), (user['id'],)).fetchone()
        if read_settings(conn, module, user) != body.expected.model_dump():
            raise HTTPException(409, 'Your saved view changed in another tab. Reload settings before saving.')
        if settings == defaults(module):
            conn.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?', (user['id'], module))
        else:
            conn.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                         (user['id'], module, json.dumps(settings)))
        return settings
