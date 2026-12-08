"""Check the bundled identifiers, database DDL copies and MySQL upgrade guard."""
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import mysql_backend

root = Path(__file__).resolve().parents[1]
catalog = json.loads((root/'web/src/iana-timezones.json').read_text(encoding='utf-8'))
assert re.fullmatch(r'20\d\d[a-z]', catalog['version'])
zones = catalog['zones']
assert sorted(set(zones)) == zones and len(zones) > 500
assert max(map(len, zones)) <= 80
assert {'UTC','US/Eastern','Asia/Kolkata','Pacific/Chatham','Antarctica/Troll',
        'America/Argentina/Buenos_Aires'}.issubset(zones)
for zone in zones:
    ZoneInfo(zone)
for rel in ('server/mysql_schema.sql','database/01_application_schema.sql',
            'database/02_FRESH_INSTALL_ALL_IN_ONE.sql','database/27_WORKSPACE_MANUAL_CONTROLS_ADD_ONLY.sql'):
    sql = (root/rel).read_text(encoding='utf-8')
    assert "display_timezone VARCHAR(80) NOT NULL DEFAULT 'local'" in sql, rel

class Connection:
    def __init__(self, size):
        self.size = size
        self.alters = 0
        self.category_columns = set() if size == 12 else {'active','description','max_days','notice_days'}
        self.category_alters = 0
        self.committed = False
        self.locked = False

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def execute(self, sql, params=None):
        self.result = {'n': 1}
        if 'GET_LOCK' in sql:
            self.locked = True
            self.result = {'acquired': 1}
        if 'CHARACTER_MAXIMUM_LENGTH AS max_length' in sql:
            self.result = {'max_length': self.size}
        if sql.startswith('ALTER TABLE leave_entitlements ADD COLUMN'):
            assert self.locked
            self.category_columns.add(sql.split()[5])
            self.category_alters += 1
        if sql.startswith('ALTER TABLE employee_security_preferences'):
            assert self.locked
            assert "VARCHAR(80) NOT NULL DEFAULT 'local'" in sql
            self.size = 80
            self.alters += 1
        if 'RELEASE_LOCK' in sql:
            self.locked = False

    def fetchall(self):
        return [{'name': name} for name in self.category_columns]

    def fetchone(self):
        return self.result

    def commit(self):
        assert self.locked
        self.committed = True

for size, expected in ((12, 1), (80, 0), (100, 0)):
    connection = Connection(size)
    for _ in range(2):
        mysql_backend._schema_initialized = False
        mysql_backend.install_schema(connection)
    assert not connection.locked and connection.committed
    assert connection.size == max(80, size) and connection.alters == expected
    assert connection.category_alters == expected * 4
print(f'PASS {len(zones)} valid IANA identifiers; four schema copies agree; old MySQL column widened only once (mocked connection)')
