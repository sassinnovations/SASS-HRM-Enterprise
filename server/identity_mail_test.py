"""Account-email readiness and both delivery paths; never connects to external SMTP."""
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as folder:
    os.environ.update(SASS_HRM_TESTING='1', DB_ENGINE='sqlite',
                      DATABASE_PATH=str(Path(folder)/'identity-mail-test.sqlite'),
                      JWT_SECRET='TEST-ONLY-synthetic-mail-test-secret-not-for-deployment')
    import identity_mail
    import main
    import accounts_v25
    import platform_plus
    import organization_setup  # noqa: F401

    good={'SMTP_HOST':'smtp.example.test','SMTP_PORT':'587','SMTP_USER':'synthetic@example.test',
          'SMTP_PASSWORD':'not-a-production-secret','SMTP_FROM':'HR <hr@example.test>',
          'PUBLIC_APP_URL':'https://hr.example.test/'}
    with TestClient(main.app) as client:
        with main.db() as c:
            for name,role,active in [('admin','admin',1),('activate','employee',0),('recovery','employee',1)]:
                c.execute('''INSERT INTO employees(code,name,email,work_email,role,designation,department,location,
                          join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,?,?)''',
                          (name,name,name+'@example.test',name+'@example.test',role,'Synthetic','Testing','Test',
                           '2026-01-01',main.hash_password('OnlySynthetic123!'),active))
        token=client.post('/api/auth/login',json={'email':'admin@example.test','password':'OnlySynthetic123!'}).json()['token']
        headers={'Authorization':'Bearer '+token}
        employee=client.post('/api/auth/login',json={'email':'recovery@example.test','password':'OnlySynthetic123!'}).json()['token']
        ordinary={'Authorization':'Bearer '+employee}
        for method,route in [('GET','status'),('POST','test')]:
            assert client.request(method,'/api/admin/email/'+route,headers=ordinary).status_code==403
            assert client.request(method,'/api/admin/email/'+route).status_code in (401,403)
        def ready():
            r=client.get('/api/admin/setup/overview',headers=headers)
            assert r.status_code==200,r.text
            assert 'not-a-production-secret' not in r.text
            return next(item['ready'] for item in r.json()['checks'] if item['key']=='smtp')
        def invite():
            return client.post('/api/admin/invitations',headers=headers,json={'employee_id':2})
        def reset():
            return client.post('/api/auth/password-reset/request',json={'email':'recovery@example.test'})
        def counts():
            with main.db() as c:
                return tuple(c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
                             for t in ('account_invites','password_reset_tokens'))
        for key,value in [('SMTP_USER',''),('SMTP_PASSWORD',''),('SMTP_PORT','xyz'),('SMTP_PORT','70000'),
                          ('PUBLIC_APP_URL','https://'),('PUBLIC_APP_URL','https://user@hr.example.test'),
                          ('PUBLIC_APP_URL','http://hr.example.test'),('SMTP_FROM','not-an-email')]:
            with (patch.dict(os.environ,{**good,key:value}),
                  patch.object(identity_mail.smtplib,'SMTP',side_effect=AssertionError('Unexpected network')),
                  patch.object(identity_mail.smtplib,'SMTP_SSL',side_effect=AssertionError('Unexpected network'))):
                assert not ready(),key
                r=invite()
                assert r.status_code==503 and 'PUBLIC_APP_URL' in r.text,r.text
                assert reset().status_code==202
                assert counts()==(0,0)
                status=client.get('/api/admin/email/status',headers=headers)
                assert status.status_code==200 and status.json()['configured'] is False
                assert 'not-a-production-secret' not in status.text
                assert status.json()['public_app_url'] is None
                assert client.post('/api/admin/email/test',headers=headers).status_code==503
        with patch.dict(os.environ,{**good,'PUBLIC_APP_URL':'http://localhost:5173'}):
            assert ready()
        with (patch.dict(os.environ,good),patch.object(identity_mail.smtplib,'SMTP') as factory):
            assert ready()
            factory.assert_not_called()
            smtp=factory.return_value.__enter__.return_value
            smtp.send_message.side_effect=OSError('synthetic SMTP failure')
            assert invite().status_code==503
            assert reset().status_code==202
            assert counts()==(0,0)
            smtp.send_message.side_effect=None
            smtp.send_message.return_value={}
            r=invite()
            assert r.status_code==201,r.text
            assert reset().status_code==202
            assert counts()==(1,1)
            sent=[c.args[0] for c in smtp.send_message.call_args_list[-2:]]
            assert [str(m['To']) for m in sent]==['activate@example.test','recovery@example.test']
            assert all('https://hr.example.test' in m.get_content() for m in sent)
            assert all(c.kwargs['context'].check_hostname for c in smtp.starttls.call_args_list)
            assert 'token' not in r.json()
            status=client.get('/api/admin/email/status',headers=headers)
            assert status.status_code==200,status.text
            body=status.json()
            assert body['configured'] is True and body['host']=='smtp.example.test' and body['transport']=='starttls'
            assert 'not-a-production-secret' not in status.text and 'SMTP_PASSWORD' not in status.text
            assert status.headers['cache-control']=='no-store'
            probe=client.post('/api/admin/email/test',headers=headers,json={'destination':'ignored@example.test'})
            assert probe.status_code==201 or probe.status_code==200,probe.text
            assert probe.json()['destination']=='admin@example.test'
            assert probe.headers['cache-control']=='no-store'
            assert 'not-a-production-secret' not in probe.text
            assert str(smtp.send_message.call_args_list[-1].args[0]['To'])=='admin@example.test'
        with (patch.dict(os.environ,{**good,'SMTP_PORT':'465','SMTP_USE_SSL':''}),
              patch.object(identity_mail.smtplib,'SMTP_SSL') as ssl_factory,
              patch.object(identity_mail.smtplib,'SMTP',side_effect=AssertionError('STARTTLS unexpected for SSL'))):
            ssl_smtp=ssl_factory.return_value.__enter__.return_value
            ssl_smtp.send_message.return_value={}
            assert client.post('/api/admin/email/test',headers=headers).status_code in (200,201)
            assert ssl_factory.called
            assert client.get('/api/admin/email/status',headers=headers).json()['transport']=='ssl'
print('PASS: one fail-closed SMTP config for readiness, invites, recovery, status and admin test mail; TLS/SSL required, no network, rollback on failure.')
