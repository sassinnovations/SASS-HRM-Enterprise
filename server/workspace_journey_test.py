"""Run a single employee journey across the five workspace pages on isolated data."""
import csv
import io
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                  JWT_SECRET='isolated-workspace-journey-test-secret-not-for-live')
from fastapi.testclient import TestClient


class FrozenLeaveClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 12, 31, 18, 31, tzinfo=timezone.utc).astimezone(tz)


with tempfile.TemporaryDirectory() as temp:
    os.environ['DATABASE_PATH']=str(Path(temp)/'workspace.sqlite3')
    import main
    with TestClient(main.app) as client, patch('leave_rules.datetime',FrozenLeaveClock):
        secret='SyntheticWorkspaceJourney2026!'
        with main.db() as c:
            for eid,code,role,manager in [(1,'HR','admin',None),(2,'MGR','manager',None),
                                         (3,'STAFF','employee',2),(4,'OTHER','employee',None)]:
                c.execute('''INSERT INTO employees
                    (id,code,name,email,work_email,role,designation,department,location,work_mode,
                     join_date,password_hash,account_active,manager_id)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?, ?,1,?)''',
                    (eid,code,code.title(),f'{eid}@workspace.test',f'{eid}@workspace.test',role,
                     'QA','Engineering','Hyderabad','Hybrid','2026-01-01',main.hash_password(secret),manager))

        def request(method,path,headers=None,body=None,status=200):
            response=client.request(method,'/api'+path,headers=headers,json=body)
            assert response.status_code==status,(method,path,response.status_code,response.text)
            return response

        def login(i):
            r=request('POST','/auth/login',body={'email':f'{i}@workspace.test','password':secret})
            return {'Authorization':'Bearer '+r.json()['token']}

        hr,mgr,employee,other=map(login,(1,2,3,4))
        tabs=login(3)
        request('PUT','/admin/organization-profile',hr,{
            'name':'Workspace QA','legal_name':'Workspace QA','country':'India',
            'contact_email':'hr@workspace.test','timezone':'Asia/Kolkata'})
        assert request('GET','/organization/identity',employee).json()['leave_timezone']=='Asia/Kolkata'
        request('POST','/leave/entitlements',hr,{'leave_type':'Study leave','days':10},201)
        leave={'leave_type':'Study leave','start_date':'2027-01-01','end_date':'2027-01-01','reason':'PRIVATE QA leave reason'}
        old={**leave,'start_date':'2026-12-31','end_date':'2026-12-31'}
        request('POST','/leave',employee,old,422)
        leave_id=request('POST','/leave',employee,leave,201).json()['id']
        day='2027-01-01'
        span='?start=2027-01-01&end=2027-01-07'
        cal='/calendar/me'+span
        coverage='/workforce/leave-coverage?month=2027-01'
        history='/self-service/activity?kind=leave'
        inbox='/workspace/inbox'
        assert request('GET',cal,employee).json()==[
            {'day':day,'kind':'Leave','title':'Study leave','status':'Pending'}]
        assert request('GET',coverage,mgr).json()['days'][0]['approved_count']==0
        assert request('GET',history+'&status=active',employee).json()['total']==1
        assert request('GET',inbox,employee).json()['unread_count']==0

        queue=request('GET',inbox,mgr).json()
        assert queue['unread_count']==1 and len(queue['items'])==1
        review=queue['items'][0]
        assert review['leave_request_id']==leave_id and review['leave_status']=='Pending'
        assert 'PRIVATE QA leave reason' not in review['body']
        request('POST',f'/leave/{leave_id}/decision',other,{'decision':'Approved'},403)
        request('POST',f'/leave/{leave_id}/decision',mgr,{'decision':'Approved'})
        assert request('GET',cal,employee).json()[0]['status']=='Approved'
        assert request('GET',cal,other).json()==[]
        team=request('GET',coverage,mgr).json()['days'][0]
        assert team['day']==day and team['approved_count']==1 and team['on_leave'][0]['leave_type'] is None
        assert request('GET',coverage,other).json()['days'][0]['approved_count']==0
        assert 'PRIVATE QA leave reason' not in str(team)
        assert request('GET',history+'&status=active',employee).json()['total']==0
        assert request('GET',history+'&status=completed',employee).json()['items'][0]['id']==leave_id
        report=request('GET','/self-service/activity.csv?kind=leave&status=completed',employee)
        rows=list(csv.DictReader(io.StringIO(report.text.lstrip('\ufeff'))))
        assert len(rows)==1 and rows[0]['Reference']==str(leave_id) and rows[0]['Status']=='Approved'
        assert 'PRIVATE QA leave reason' not in report.text

        notices=request('GET',inbox+'?filter=unread',employee).json()
        notice=notices['items'][0]
        assert notices['unread_count']==1 and len(notices['items'])==1
        assert notice['title']==f'Leave request #{leave_id} approved'
        assert notice['leave_request_id']==leave_id and notice['leave_status']=='Approved'
        assert 'approved by Mgr (reporting manager)' in notice['body']
        assert 'PRIVATE QA leave reason' not in notice['body']
        handled=request('GET',inbox,mgr).json()
        assert handled['items']==[] and handled['unread_count']==0
        assert request('GET',inbox,other).json()['items']==[]
        request('POST',f'{inbox}/{notice["id"]}/archive',employee)
        assert request('GET',inbox,employee).json()['unread_count']==0
        assert request('GET',history+'&status=completed',employee).json()['total']==1
        assert request('GET',cal,employee).json()[0]['status']=='Approved'

        shortcuts='/self-service/shortcuts'
        pages=['coverage','selfservice','inbox','calendar','mysecurity']
        assert request('PUT',shortcuts,employee,{'pages':pages,'expected_pages':[]}).json()['pages']==pages
        assert request('GET',shortcuts,other).json()['pages']==[]
        request('PUT',shortcuts,tabs,{'pages':[],'expected_pages':[]},409)
        assert request('GET',shortcuts,employee).json()['pages']==pages
        assert request('GET','/security/me/activity',employee).json()['current_session_expires_at']
        request('POST','/security/me/revoke-all',employee)
        for path in (cal,coverage,history,inbox,shortcuts,'/security/me/activity'):
            request('GET',path,tabs,status=401)
        assert request('GET',cal,login(3)).json()[0]['status']=='Approved'
        request('GET','/security/me/activity',other)
print('PASS: company-year rollover, approval across Calendar/Coverage/History/Inbox, shortcut persistence and session revocation')
