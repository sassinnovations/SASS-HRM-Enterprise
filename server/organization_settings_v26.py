"""SASS organization settings and office directory (additive, admin-scoped).

Workspace display preferences do not retroactively change
payroll, statutory rules, approved policies, leave balances or attendance.
"""
from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

from main import DB_ENGINE, app, audit, db, require_hr, current_user
from leave_rules import leave_timezone, lock_clause, write_lock


def now_utc():
    return datetime.now(timezone.utc).isoformat()


@app.on_event('startup')
def create_sqlite_organization_settings():
    # MySQL uses the additive, CREATE TABLE IF NOT EXISTS migrations in mysql_schema.sql.
    if DB_ENGINE == 'mysql':
        return
    with db() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS organization_preferences (
            id INTEGER PRIMARY KEY, currency TEXT NOT NULL,
            date_format TEXT NOT NULL, week_start TEXT NOT NULL,
            fiscal_year_start_month INTEGER NOT NULL, hours_per_day INTEGER NOT NULL,
            updated_at TEXT NOT NULL, updated_by INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS organization_offices (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL UNIQUE, city TEXT NOT NULL, country TEXT NOT NULL,
            address TEXT NOT NULL, timezone TEXT NOT NULL, is_active INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT NOT NULL, updated_by INTEGER NOT NULL
        );
        ''')


class Preferences(BaseModel):
    currency: Literal['INR', 'USD', 'GBP', 'EUR', 'AED', 'CAD', 'AUD'] = 'INR'
    date_format: Literal['DD/MM/YYYY', 'MM/DD/YYYY', 'YYYY-MM-DD'] = 'DD/MM/YYYY'
    week_start: Literal['Monday', 'Sunday', 'Saturday'] = 'Monday'
    fiscal_year_start_month: int = Field(default=4, ge=1, le=12)
    hours_per_day: int = Field(default=8, ge=1, le=16)


DEFAULT_PREFERENCES = Preferences().model_dump()


@app.get('/api/admin/organization/settings')
def read_preferences(user=Depends(require_hr)):
    with db() as conn:
        record = conn.execute('''SELECT currency,date_format,week_start,
            fiscal_year_start_month,hours_per_day,updated_at FROM organization_preferences WHERE id=1''').fetchone()
    return dict(record) if record else {**DEFAULT_PREFERENCES, 'updated_at': None}


@app.put('/api/admin/organization/settings')
def save_preferences(body: Preferences, user=Depends(require_hr)):
    fields = body.model_dump()
    timestamp = now_utc()
    with db() as conn:
        if conn.execute('SELECT 1 FROM organization_preferences WHERE id=1').fetchone():
            conn.execute('''UPDATE organization_preferences SET currency=?,date_format=?,
                week_start=?,fiscal_year_start_month=?,hours_per_day=?,
                updated_at=?,updated_by=? WHERE id=1''',
                (*fields.values(), timestamp, user['id']))
        else:
            conn.execute('''INSERT INTO organization_preferences
                (id,currency,date_format,week_start,fiscal_year_start_month,hours_per_day,updated_at,updated_by)
                VALUES(1,?,?,?,?,?,?,?)''', (*fields.values(), timestamp, user['id']))
        audit(conn, user['id'], 'organization.preferences.updated', 'organization:1')
    return {'message': 'Workspace preferences saved', **fields}


class Office(BaseModel):
    code: str = Field(min_length=2, max_length=24)
    name: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=2, max_length=90)
    country: str = Field(min_length=2, max_length=80)
    address: str = Field(default='', max_length=500)
    timezone: str = Field(min_length=3, max_length=80)
    is_active: bool = True


def validate_office(body: Office):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,23}', body.code.strip()):
        raise HTTPException(422, 'Office code must be 2–24 letters, digits, underscores or hyphens')
    if any(not getattr(body, field).strip() for field in ('name', 'city', 'country')):
        raise HTTPException(422, 'Office name, city and country are required')
    try:
        ZoneInfo(body.timezone)
    except (ZoneInfoNotFoundError, ValueError):
        raise HTTPException(422, 'Use an IANA timezone such as Asia/Kolkata')


def office_values(body: Office):
    return (body.code.strip().upper(), body.name.strip(), body.city.strip(),
            body.country.strip(), body.address.strip(), body.timezone, int(body.is_active))


def location_key(value: str) -> str:
    return (value or '').strip().casefold()


def office_directory(conn):
    """Resolve each HRIS location once, without writing inferred links to employees."""
    offices = [dict(row, employee_count=0, remote_employee_count=0, unresolved_city_count=0)
               for row in conn.execute('SELECT * FROM organization_offices ORDER BY name').fetchall()]
    by_name, by_code, by_city = defaultdict(list), defaultdict(list), defaultdict(list)
    linked_fields = defaultdict(set)
    for office in offices:
        by_name[location_key(office['name'])].append(office)
        by_code[location_key(office['code'])].append(office)
        if office['is_active']:
            by_city[location_key(office['city'])].append(office)

    # Count the same people as GET /api/employees, regardless of sign-in status.
    # Grouping avoids a separate directory scan for every office.
    groups = conn.execute("""
        SELECT location, COUNT(*) AS total,
               SUM(CASE WHEN work_mode='Remote' THEN 1 ELSE 0 END) AS remote_total
        FROM employees WHERE account_deleted_at IS NULL GROUP BY location
    """).fetchall()
    for group in groups:
        key = location_key(group['location'])
        if not key:
            continue
        # Preserve explicit office names first, then codes. Never split a city
        # total across branches or attribute the same people to both offices.
        for field, index in (('name', by_name), ('code', by_code), ('city', by_city)):
            matches = index.get(key)
            if not matches:
                continue
            if len(matches) == 1:
                office = matches[0]
                office['employee_count'] += int(group['total'])
                office['remote_employee_count'] += int(group['remote_total'])
                linked_fields[office['id']].add(field)
            elif field == 'city':
                for office in matches:
                    office['unresolved_city_count'] += int(group['total'])
            break
    return offices, linked_fields


# Other legacy records refer to an office by its name.
OFFICE_LOCATION_TABLES = ('departments', 'shifts', 'holidays', 'jobs')


def office_references(conn, office, replacement: Office | None = None) -> list[str]:
    removing = replacement is None or not replacement.is_active
    changed = {key for key in ('name', 'city', 'code')
               if removing or location_key(office[key]) != location_key(getattr(replacement, key))}
    if not changed:
        return []
    _, links = office_directory(conn)
    references = ['employees'] if links[office['id']] & changed else []
    if 'name' in changed:
        references.extend(table for table in OFFICE_LOCATION_TABLES
                          if conn.execute(f'SELECT 1 FROM {table} WHERE LOWER(location)=LOWER(?) LIMIT 1',
                                          (office['name'],)).fetchone())
    return references


def check_duplicates(conn, code: str, name: str, exclude: int = -1):
    row = conn.execute('''SELECT id FROM organization_offices
        WHERE (LOWER(code)=LOWER(?) OR LOWER(name)=LOWER(?)) AND id<>?''',
        (code, name, exclude)).fetchone()
    if row:
        raise HTTPException(409, 'An office already uses this code or name')


@app.get('/api/admin/organization/offices')
def get_offices(user=Depends(require_hr)):
    with db() as conn:
        offices, _ = office_directory(conn)
        return offices


@app.post('/api/admin/organization/offices', status_code=201)
def create_office(body: Office, user=Depends(require_hr)):
    validate_office(body)
    values = office_values(body)
    try:
        with db() as conn:
            check_duplicates(conn, values[0], values[1])
            conn.execute('''INSERT INTO organization_offices
                (code,name,city,country,address,timezone,is_active,updated_at,updated_by)
                VALUES(?,?,?,?,?,?,?,?,?)''', (*values, now_utc(), user['id']))
            audit(conn, user['id'], 'organization.office.created', f'office:{values[0]}')
    except sqlite3.IntegrityError:
        raise HTTPException(409, 'Office code or name already exists')
    return {'message': 'Office created'}


@app.put('/api/admin/organization/offices/{office_id}')
def update_office(office_id: int, body: Office, user=Depends(require_hr)):
    validate_office(body)
    values = office_values(body)
    try:
        with db() as conn:
            write_lock(conn, DB_ENGINE)
            old = conn.execute('SELECT * FROM organization_offices WHERE id=?' + lock_clause(DB_ENGINE),
                               (office_id,)).fetchone()
            if not old:
                raise HTTPException(404, 'Office not found')
            references = office_references(conn, old, body)
            if references:
                raise HTTPException(409, 'Reassign linked ' + ', '.join(references) +
                                    ' before changing this location or deactivating the office')
            check_duplicates(conn, values[0], values[1], office_id)
            conn.execute('''UPDATE organization_offices SET code=?,name=?,city=?,country=?,
                address=?,timezone=?,is_active=?,updated_at=?,updated_by=? WHERE id=?''',
                (*values, now_utc(), user['id'], office_id))
            audit(conn, user['id'], 'organization.office.updated', f'office:{office_id}')
    except sqlite3.IntegrityError:
        raise HTTPException(409, 'Office code or name already exists')
    return {'message': 'Office updated'}


class OfficeDelete(BaseModel):
    confirm: Literal['DELETE']
    reason: str = Field(min_length=5, max_length=500)


@app.delete('/api/admin/organization/offices/{office_id}')
def delete_office(office_id: int, body: OfficeDelete, user=Depends(require_hr)):
    reason = body.reason.strip()
    if len(reason) < 5:
        raise HTTPException(422, 'Explain the reason for deleting this office (5+ characters)')
    with db() as conn:
        write_lock(conn,DB_ENGINE)
        old = conn.execute('SELECT id,name FROM organization_offices WHERE id=?'+lock_clause(DB_ENGINE), (office_id,)).fetchone()
        if old is None:
            raise HTTPException(404, 'Office not found')
        # Avoid orphaning free-text location references in other HR workflows.
        references = office_references(conn, old)
        if references:
            raise HTTPException(409, 'Reassign linked ' + ', '.join(references) +
                                ' before deleting this office')
        conn.execute('DELETE FROM organization_offices WHERE id=?', (office_id,))
        audit(conn, user['id'], 'organization.office.deleted', f'office:{office_id}', reason)
    return {'message': 'Office deleted'}


@app.get('/api/organization/identity')
def organization_identity(user=Depends(current_user)):
    """Workplace label and leave time zone for signed-in staff."""
    with db() as conn:
        record = conn.execute('SELECT name FROM organization_profile WHERE id=1').fetchone()
        zone = leave_timezone(conn)
    return {'name': record['name'] if record else 'SASS Innovations', 'leave_timezone': zone.key}
