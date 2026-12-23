"""Phase 35: owner-scoped aggregate CSV reports and actual read-only data checks."""
import json
from typing import Literal
from fastapi import Depends, HTTPException, Query
from pydantic import Field, ValidationError
from main import app, db, DB_ENGINE, require_hr, rows, audit
from leave_rules import write_lock, lock_clause
from personnel_review_workflows import Body, now

base='/api/report-quality'
# All queries are fixed. No SQL or field names are accepted from clients.
REPORTS={
 'active_headcount': "SELECT department AS category, COUNT(*) AS total FROM employees WHERE account_active=1 AND account_deleted_at IS NULL GROUP BY department ORDER BY department",
 'candidate_pipeline': 'SELECT stage AS category, COUNT(*) AS total FROM candidates GROUP BY stage ORDER BY stage',
 'leave_status': 'SELECT status AS category, COUNT(*) AS total FROM leave_requests GROUP BY status ORDER BY status',
}
RULES={
 'missing_work_details': "(department IS NULL OR TRIM(department)='' OR designation IS NULL OR TRIM(designation)='' OR location IS NULL OR TRIM(location)='')",
 'missing_work_email': "(work_email IS NULL OR TRIM(work_email)='')",
 'missing_join_date': "(join_date IS NULL OR TRIM(join_date)='')",
}
RuleCode=Literal['missing_work_details','missing_work_email','missing_join_date']
class Rule(Body):
    rule_code:RuleCode


def lock_owner(c,user):
    write_lock(c,DB_ENGINE)
    c.execute('SELECT id FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(user['id'],)).fetchone()


class CheckView(Body):
    run_rule:Literal['all','missing_work_details','missing_work_email','missing_join_date']='all'
    history_rule:RuleCode|None=None
    result:Literal['all','findings','clear','empty']='all'
    page_size:Literal[10,25,50]=25
class CheckViewUpdate(Body):
    settings:CheckView
    expected:CheckView
CHECK_VIEW_KEY='database_quality_checks'

def read_check_view(c,uid):
    r=c.execute('SELECT settings_json FROM employee_service_view_settings WHERE employee_id=? AND module=?',(uid,CHECK_VIEW_KEY)).fetchone()
    if r:
        try:return CheckView.model_validate_json(r['settings_json'])
        except (ValidationError,TypeError):pass
    return CheckView()

@app.get(base+'/check-view')
def get_check_view(user=Depends(require_hr)):
    with db() as c:return read_check_view(c,user['id'])

@app.put(base+'/check-view')
def put_check_view(body:CheckViewUpdate,user=Depends(require_hr)):
    with db() as c:
        lock_owner(c,user)
        if read_check_view(c,user['id'])!=body.expected:raise HTTPException(409,'Saved view changed; reload before saving')
        if body.settings==CheckView():
            c.execute('DELETE FROM employee_service_view_settings WHERE employee_id=? AND module=?',(user['id'],CHECK_VIEW_KEY))
        else:
            c.execute("""INSERT INTO employee_service_view_settings(employee_id,module,settings_json) VALUES(?,?,?)
                ON CONFLICT(employee_id,module) DO UPDATE SET settings_json=excluded.settings_json""",
                (user['id'],CHECK_VIEW_KEY,body.settings.model_dump_json()))
        return body.settings

@app.get(base+'/checks')
def checks(offset:int=Query(0,ge=0,le=10000000),limit:int=Query(100,ge=1,le=100),rule:RuleCode|None=None,
           result:Literal['all','findings','clear','empty']='all',user=Depends(require_hr)):
    conditions=[];params=[]
    if rule:
        conditions.append('rule_code=?');params.append(rule)
    if result!='all':
        conditions.append({'findings':'failed_count>0','clear':'checked_count>0 AND failed_count=0','empty':'checked_count=0'}[result])
    where=' WHERE '+' AND '.join(conditions) if conditions else ''
    with db() as c:
        return rows(c.execute('SELECT id,rule_code,checked_count,failed_count,started_at,finished_at FROM hr_data_quality_rule_executions'+where+
                              ' ORDER BY id DESC LIMIT ? OFFSET ?', [*params,limit+1,offset]))

def execute_quality_checks(c,codes,user):
    start=now()
    # Whitelisted expressions only, with one read snapshot and one shared denominator.
    sums=','.join(f'COALESCE(SUM(CASE WHEN {RULES[code]} THEN 1 ELSE 0 END),0) AS {code}' for code in codes)
    counts=c.execute('SELECT COUNT(*) AS checked_count,'+sums+
                     ' FROM employees WHERE account_active=1 AND account_deleted_at IS NULL').fetchone()
    checked=int(counts['checked_count']);finish=now();result=[]
    for code in codes:
        failed=int(counts[code])
        rid=c.execute('INSERT INTO hr_data_quality_rule_executions(rule_code,checked_count,failed_count,started_at,finished_at) VALUES(?,?,?,?,?)',
                      (code,checked,failed,start,finish)).lastrowid
        audit(c,user['id'],'phase35.quality.checked',str(rid),code)
        result.append({'id':rid,'rule_code':code,'checked_count':checked,'failed_count':failed})
    return result

@app.post(base+'/checks',status_code=201)
def run_check(body:Rule,user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        return execute_quality_checks(c,[body.rule_code],user)[0]

@app.post(base+'/checks-batch',status_code=201)
def run_all_checks(user=Depends(require_hr)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        return execute_quality_checks(c,list(RULES),user)

@app.on_event('startup')
def initialize_phase35():
    if DB_ENGINE!='sqlite':return
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS hr_data_quality_rule_executions(id INTEGER PRIMARY KEY,policy_id BIGINT REFERENCES hr_data_quality_policies(id) ON DELETE SET NULL,rule_code VARCHAR(80) NOT NULL,checked_count BIGINT NOT NULL,failed_count BIGINT NOT NULL,started_at TEXT NOT NULL,finished_at TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
''')
