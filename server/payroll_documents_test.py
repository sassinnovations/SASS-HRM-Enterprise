"""Isolated document regression. Never imports the reference employee's personal data."""
import os,tempfile,io,zipfile,base64
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pathlib import Path
os.environ.update(SASS_HRM_TESTING='1',DB_ENGINE='sqlite',JWT_SECRET='isolated-payroll-documents-secret-more-than-forty-characters',PAYROLL_PUBLICATION_ENABLED='1',PAYROLL_DUAL_APPROVAL_ENABLED='1')
from fastapi.testclient import TestClient
from docx import Document
brand_bytes=Path(__file__).with_name("payslip_brand.png").read_bytes()
def media(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return [z.read(n) for n in z.namelist() if n.startswith('word/media/')]
def assert_brand(data):assert brand_bytes in media(data), 'Official payslip logo missing'
def pdf_logo(data,expected):
    assert data.startswith(b'%PDF')
    # Optional pixel-level validation in environments with PyMuPDF installed.
    try:import fitz
    except ImportError:
        assert (b'/Subtype /Image' in data)==bool(expected);return
    with fitz.open(stream=data,filetype='pdf') as pdf:
        images=[img for page in pdf for img in page.get_images(full=True)]
        if expected is None:assert not images;return
        assert len(images)==1
        extracted=pdf.extract_image(images[0][0])['image']
        with Image.open(io.BytesIO(extracted)) as actual, Image.open(io.BytesIO(expected)) as ref:
            assert actual.size==ref.size and actual.convert('RGB').tobytes()==ref.convert('RGB').tobytes()

with tempfile.TemporaryDirectory(prefix='sass-payroll-docs-') as d:
    os.environ['DATABASE_PATH']=str(Path(d)/'test.db')
    import main
    with TestClient(main.app) as client:
        pw='PayrollDocTesting!123'
        with main.db() as c:
            for code,name,role in [('HR1','Payroll Admin One','admin'),('HR2','Payroll Admin Two','admin'),('TEST01','Sample Employee','employee'),('TEST02','Other Employee','employee')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active) VALUES(?,?,?,?,?,?,?,?,?,1)',(code,name,code.lower()+'@sass.invalid',role,'Analyst','Test','Test','2026-01-01',main.hash_password(pw)))
            eid=c.execute("SELECT id FROM employees WHERE code='TEST01'").fetchone()['id'];other=c.execute("SELECT id FROM employees WHERE code='TEST02'").fetchone()['id']
        def auth(code):
            r=client.post('/api/auth/login',json={'email':code.lower()+'@sass.invalid','password':pw});assert r.status_code==200,r.text;return {'Authorization':'Bearer '+r.json()['token']}
        hr,hr2,staff,other_staff=map(auth,['HR1','HR2','TEST01','TEST02'])
        # The archive employee selector must work before any published payroll exists.
        roster='/api/payroll-v2/payslip-employees'
        with main.db() as c:
            for code,name,active,deleted in [('NO_PAY','No salary package',1,None),('FORMER','Inactive employee',0,None),('REMOVED','Deleted without salary history',0,'2026-01-01')]:
                c.execute('INSERT INTO employees(code,name,email,role,designation,department,location,join_date,password_hash,account_active,account_deleted_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(code,name,code.lower()+'@sass.invalid','employee','Analyst','Test','Test','2026-01-01',main.hash_password(pw),active,deleted))
        r=client.get(roster,headers=hr);assert r.status_code==200,r.text
        people={x['code']:x for x in r.json()}
        assert {'HR1','HR2','TEST01','TEST02','NO_PAY','FORMER'}<=people.keys() and 'REMOVED' not in people
        assert all(x['department']=='Test' for x in people.values())
        status=f'/api/payroll-v2/payslip-archive-status/{eid}'
        assert client.get(status,headers=hr).json()==[]
        assert client.get(status,headers=staff).status_code==403 and client.get(status).status_code==401
        assert client.get('/api/payroll-v2/payslip-archive-status/99999999',headers=hr).status_code==404
        assert all(x['has_published']==0 for x in people.values()) and people['FORMER']['active']==0
        assert r.headers['cache-control']=='no-store, private'
        assert client.get(roster,headers=staff).status_code==403 and client.get(roster).status_code==401
        assert client.get(f'/api/payroll-v2/payslip-archive?employee_id={people["NO_PAY"]["id"]}',headers=hr).json()==[]
        assert client.get(f'/api/payroll-v2/payslip-archive?employee_id={people["NO_PAY"]["id"]}',headers=staff).status_code==403
        for person in [eid,other]:
            r=client.put(f'/api/payroll-v2/salary-packages/{person}',headers=hr,json={'employee_id':person,'basic':30000,'hra':15000,'allowance':15000,'pf_enabled':True,'professional_tax':200,'tds_mode':'manual','monthly_tds':0});assert r.status_code==200,r.text
        r=client.post('/api/payroll-v2/runs',headers=hr,json={'month':'2026-10'});assert r.status_code==201,r.text;rid=r.json()['id'];base=f'/api/payroll-v2/runs/{rid}';edit=f'{base}/employees/{eid}/correction';monthly=f'/api/payroll-v2/payslip-documents/{eid}/2026-10';annual=f'/api/payroll-v2/annual-documents/{eid}/2026'
        r=client.get(status,headers=hr);assert r.json()==[{'run_id':rid,'month':'2026-10','status':'Draft','included':1}] and r.headers['cache-control']=='no-store, private'
        assert client.get(f'/api/payroll-v2/payslip-archive-status/{people["NO_PAY"]["id"]}',headers=hr).json()==[{'run_id':rid,'month':'2026-10','status':'Draft','included':0}]
        assert all(x['has_published']==0 for x in client.get(roster,headers=hr).json()),'Draft payroll must not appear as published'
        assert client.get(monthly+'/pdf',headers=staff).status_code==404
        initial_preview=client.get(status+'?include_preview=true',headers=hr).json()[0]['preview'];assert initial_preview['pay_date'] is None and initial_preview['total_earnings']>0
        assert client.get(edit,headers=staff).status_code==403
        original=client.get(edit,headers=hr).json()
        fixed={**original,'basic':35000,'hra':17500,'allowance':17500,'employee_pf':3000,'professional_tax':200,'employee_esi':0,'income_tax_tds':0,'extra_earnings':[{'label':'Prior month adjustment','amount':500}],'extra_deductions':[],'paid_days':19,'lop_days':0,'pay_date':'2026-10-31','reason':'Finance verified exact amounts'}
        r=client.put(edit,headers=hr,json=fixed);assert r.status_code==200,r.text;assert r.json()['item']['net']==67300
        # HR preview amounts come from the same saved record, and are never published to staff.
        preview=f'{base}/employees/{eid}/preview-document'; annual_preview=f'/api/payroll-v2/annual-preview-documents/{eid}/2026'
        r=client.get(status+'?include_preview=true',headers=hr);assert r.status_code==200,r.text
        assert r.json()[0]['preview']=={'pay_date':'2026-10-31','total_earnings':70500.0,'deductions':3200.0,'net':67300.0,'manual_entry_required':False}
        assert client.get(status+'?include_preview=true',headers=staff).status_code==403
        assert client.get(status+'?include_preview=true',headers=hr).headers['cache-control']=='no-store, private'
        assert client.get(f'/api/payroll-v2/payslip-archive-status/{people["NO_PAY"]["id"]}?include_preview=true',headers=hr).json()[0].get('preview') is None
        for root in (preview,annual_preview):
            for ext in ('pdf','docx'):
                path=root+'/'+ext
                assert client.get(path,headers=staff).status_code==403
                assert client.get(path).status_code==401
                r=client.get(path,headers=hr);assert r.status_code==200,r.text[:200];assert r.headers['cache-control']=='no-store, private'
                assert 'preview' in r.headers['content-disposition']
                if ext=='pdf':
                    assert r.content.startswith(b'%PDF')
                    try:import fitz
                    except ImportError:fitz=None
                    if fitz:
                        with fitz.open(stream=r.content,filetype='pdf') as pdf:
                            assert all('NOT AN OFFICIAL PAYSLIP' in page.get_text() for page in pdf)
                            assert '67,300.00' in ''.join(page.get_text() for page in pdf)
                else:
                    assert_brand(r.content);doc=Document(io.BytesIO(r.content))
                    assert 'NOT AN OFFICIAL PAYSLIP' in doc.sections[0].header.paragraphs[0].text
                    text=' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells);assert '67,300.00' in text
                if os.getenv('PAYSLIP_PREVIEW_TEST_OUTPUT'):
                    out=Path(os.environ['PAYSLIP_PREVIEW_TEST_OUTPUT']);out.mkdir(parents=True,exist_ok=True);(out/('annual' if root==annual_preview else 'monthly')).with_suffix('.'+ext).write_bytes(r.content)
        assert client.get(monthly+'/pdf',headers=hr).status_code==404
        assert client.get(annual+'/docx',headers=hr).status_code==404
        assert client.put(edit,headers=hr,json=fixed).status_code==409
        assert not client.get(base,headers=hr).json()['draft_out_of_date']
        corrected=client.get(edit,headers=hr).json();assert corrected['has_manual_correction']
        discard={'expected_token':corrected['expected_token'],'confirm':'DELETE','reason':'Reverse mistaken test adjustment'}
        assert client.request('DELETE',edit,headers=staff,json=discard).status_code==403
        assert client.request('DELETE',edit,headers=hr,json={**discard,'expected_token':original['expected_token']}).status_code==409
        r=client.request('DELETE',edit,headers=hr,json=discard);assert r.status_code==200,r.text
        restored=client.get(edit,headers=hr).json();assert not restored['has_manual_correction'] and restored['basic']==original['basic']
        assert client.request('DELETE',edit,headers=hr,json=discard).status_code==409
        r=client.put(edit,headers=hr,json={**fixed,'expected_token':restored['expected_token']});assert r.status_code==200,r.text
        assert any(x['action']=='employee_correction_deleted' for x in client.get(base+'/history',headers=hr).json())
        checks={'roster':True,'adjustments':True,'statutory':True}
        r=client.post(base+'/transition',headers=hr,json={'action':'review','reviewed':True,'note':'Finance reviewed actual payroll','checklist':checks});assert r.status_code==200,r.text
        assert client.get(status,headers=hr).json()[0]['status']=='Reviewed'
        assert client.get(preview+'/docx',headers=hr).status_code==200
        assert client.get(status+'?include_preview=true',headers=hr).json()[0]['preview']['net']==67300
        assert client.put(edit,headers=hr,json=fixed).status_code==409
        assert client.post(base+'/transition',headers=hr,json={'action':'publish','reviewed':True}).status_code==409
        r=client.post(base+'/transition',headers=hr2,json={'action':'publish','reviewed':True});assert r.status_code==200,r.text
        assert client.get(status,headers=hr).json()==[{'run_id':rid,'month':'2026-10','status':'Published','included':1}]
        assert client.get(preview+'/pdf',headers=hr).status_code==409
        assert client.get(annual_preview+'/pdf',headers=hr).status_code==404
        assert 'preview' not in client.get(status+'?include_preview=true',headers=hr).json()[0]
        people={x['code']:x for x in client.get(roster,headers=hr).json()}
        assert people['TEST01']['has_published']==people['TEST02']['has_published']==1
        assert people['NO_PAY']['has_published']==0 and people['FORMER']['active']==0
        assert len(people)==len(client.get(roster,headers=hr).json()),'Employee choices must not duplicate'
        # Remove only the new synthetic fixtures; other tests require the original roster.
        with main.db() as c:c.execute("DELETE FROM employees WHERE code IN ('NO_PAY','FORMER','REMOVED')")
        assert client.get(monthly+'/pdf',headers=other_staff).status_code==403
        assert client.get(monthly+'/pdf').status_code==401
        assert client.get(annual+'/docx',headers=other_staff).status_code==403
        assert client.get(base+'/payslip-bundle/both',headers=staff).status_code==403
        assert client.put(edit,headers=hr,json=fixed).status_code==409
        own=client.get('/api/payroll-v2/my-statements',headers=staff).json()[0];assert own['net']==67300 and 'manual_base' not in own and 'manual_reason' not in own
        for ext in ('pdf','docx'):
            m=client.get(monthly+'/'+ext,headers=staff);a=client.get(annual+'/'+ext,headers=staff)
            assert m.status_code==a.status_code==200,(m.text[:100],a.text[:100]);assert m.headers['cache-control']=='no-store, private'
            if ext=='pdf':assert m.content.startswith(b'%PDF') and a.content.startswith(b'%PDF')
            else:
                assert_brand(m.content);assert_brand(a.content)
                doc=Document(io.BytesIO(m.content));text=' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells);assert '67,300.00' in text and 'Prior month adjustment' in text and '2026-10-31' in text
                doc=Document(io.BytesIO(a.content));text=' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells);assert '1 of 12' in text and 'Not published' in text and '67,300.00' in text
            if os.getenv('PAYSLIP_TEST_OUTPUT'):
                out=Path(os.environ['PAYSLIP_TEST_OUTPUT']);out.mkdir(parents=True,exist_ok=True);(out/f'monthly.{ext}').write_bytes(m.content);(out/f'annual.{ext}').write_bytes(a.content)
        r=client.get(base+'/payslip-bundle/both',headers=hr);assert r.status_code==200,r.text
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            assert len(z.namelist())==4 and z.testzip() is None
            for n in z.namelist():
                if n.endswith(".docx"):assert_brand(z.read(n))
        r=client.get('/api/payroll-v2/payslip-archive',headers=staff);assert r.json()[0]['net']==67300
        assert client.get(f'/api/payroll-v2/payslip-archive?employee_id={other}',headers=staff).status_code==403
        periods='/api/payroll-v2/payslip-archive-periods'
        r=client.get(periods,headers=hr);assert r.status_code==200 and r.json()==[{'run_id':rid,'month':'2026-10','employee_count':2}],r.text
        assert r.headers['cache-control']=='no-store, private'
        assert client.get(periods,headers=staff).status_code==403
        assert client.get(periods).status_code==401
        r=client.get('/api/payroll-v2/payslip-archive',headers=staff);assert r.headers['cache-control']=='no-store, private'
        item=r.json()[0];assert item['total_earnings']==70500 and item['reimbursements']==0 and item['pay_date']=='2026-10-31' and item['published_at']
        bundle=f'/api/payroll-v2/employee-payslip-bundle/{eid}/2026'
        assert client.get(bundle+'/both',headers=other_staff).status_code==403
        assert client.get(bundle+'/both').status_code==401
        assert client.get(f'/api/payroll-v2/employee-payslip-bundle/{eid}/2025/both',headers=staff).status_code==404
        assert client.get(f'/api/payroll-v2/employee-payslip-bundle/{eid}/10000/both',headers=staff).status_code==422
        for kind,exts in [('pdf',['pdf']),('docx',['docx']),('both',['pdf','docx'])]:
            r=client.get(bundle+'/'+kind,headers=staff);assert r.status_code==200,r.text[:200]
            assert r.headers['cache-control']=='no-store, private'
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                assert set(z.namelist())=={f'payslip-{eid}-2026-10.{ext}' for ext in exts} and z.testzip() is None
                for n in z.namelist():
                    if n.endswith('.docx'):assert_brand(z.read(n))
                    else:pdf_logo(z.read(n),brand_bytes)
        r=client.get(base+'/history',headers=hr);assert any(x['action']=='employee_correction' for x in r.json())
        r=client.get('/api/payroll-v2/annual-payslip-bundle/2026/both',headers=hr);assert r.status_code==200,r.text
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            assert len(z.namelist())==4 and z.testzip() is None
            for n in z.namelist():
                if n.endswith(".docx"):assert_brand(z.read(n))
        assert client.get('/api/payroll-v2/annual-payslip-bundle/2026/both',headers=staff).status_code==403
        assert client.request('DELETE',edit,headers=hr,json=discard).status_code==409
        # Logo settings are organization-wide, private to administrators, and independent of compensation guidance.
        brand='/api/payroll-v2/branding'; settings='/api/compensation/settings'
        initial=client.get(brand,headers=hr).json();assert initial['mode']=='default' and base64.b64decode(initial['preview_base64'])==brand_bytes
        guidance=client.get(settings,headers=hr).json()['settings'];guidance['payroll_cutoff_day']=24
        assert client.put(settings,headers=hr,json=guidance).status_code==200
        assert client.get(brand,headers=staff).status_code==403
        assert client.get(brand).status_code==401
        def encoded(fmt,size,color):
            b=io.BytesIO();Image.new('RGB',size,color).save(b,format=fmt);return base64.b64encode(b.getvalue()).decode()
        png=encoded('PNG',(180,80),'navy');jpeg=encoded('JPEG',(80,180),'gold')
        custom={'mode':'custom','expected_revision':initial['revision'],'image_base64':png}
        assert client.put(brand,headers=staff,json=custom).status_code==403
        for invalid in ['!!!!',base64.b64encode(b'%PDF not an image').decode(),encoded('PNG',(8,8),'red')]:
            assert client.put(brand,headers=hr,json={**custom,'image_base64':invalid}).status_code==422
        r=client.put(brand,headers=hr,json=custom);assert r.status_code==200,r.text
        current=r.json();assert current['mode']=='custom'
        assert client.put(brand,headers=hr,json=custom).status_code==409
        def check_exports(expected):
            for root in (monthly,annual):
                pdf=client.get(root+'/pdf',headers=staff);doc=client.get(root+'/docx',headers=staff)
                assert pdf.status_code==doc.status_code==200
                assert media(doc.content)==([expected] if expected else [])
                pdf_logo(pdf.content,expected)
            for path in (base+'/payslip-bundle/both','/api/payroll-v2/annual-payslip-bundle/2026/both',bundle+'/both'):
                r=client.get(path,headers=hr);assert r.status_code==200,r.text
                with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                    assert len(z.namelist())==(2 if path==bundle+'/both' else 4)
                    for n in z.namelist():
                        if n.endswith('.docx'):assert media(z.read(n))==([expected] if expected else [])
                        else:pdf_logo(z.read(n),expected)
        check_exports(base64.b64decode(current['preview_base64']))
        # Two administrators starting from the same revision cannot silently overwrite each other.
        def replace_logo(_):return client.put(brand,headers=hr,json={'mode':'custom','expected_revision':current['revision'],'image_base64':jpeg}).status_code
        with ThreadPoolExecutor(max_workers=2) as pool:assert sorted(pool.map(replace_logo,range(2)))==[200,409]
        current=client.get(brand,headers=hr).json();replacement=base64.b64decode(current['preview_base64']);assert replacement!=base64.b64decode(png)
        check_exports(replacement)
        remove={'expected_revision':current['revision'],'confirm':'DELETE'}
        assert client.request('DELETE',brand,headers=staff,json=remove).status_code==403
        r=client.request('DELETE',brand,headers=hr,json=remove);assert r.status_code==200,r.text;current=r.json();assert current['mode']=='none' and current['preview_base64'] is None
        check_exports(None)
        r=client.put(brand,headers=hr,json={'mode':'default','expected_revision':current['revision']});assert r.status_code==200,r.text
        check_exports(brand_bytes)
        assert client.get(settings,headers=hr).json()['settings']==guidance
        assert client.get('/api/payroll-v2/payslip-archive',headers=staff).json()[0]['net']==67300
        with main.db() as c:
            actions=[x['action'] for x in main.rows(c.execute("SELECT action FROM audit_events WHERE target='compensation_settings:2'"))]
            assert {'payroll.branding.uploaded','payroll.branding.removed','payroll.branding.restored'}<=set(actions)

        # Manual-only mode outside the fixed automatic ruleset must require every employee to enter exact amounts.
        r=client.post('/api/payroll-v2/runs',headers=hr,json={'month':'2028-01','manual_only':True});assert r.status_code==201,r.text
        future=f'/api/payroll-v2/runs/{r.json()["id"]}'
        decision={'action':'review','reviewed':True,'note':'Finance verified manual payroll','checklist':checks}
        assert client.post(future+'/transition',headers=hr,json=decision).status_code==409
        for person in [eid,other]:
            path=future+f'/employees/{person}/correction';form=client.get(path,headers=hr).json();form.update(reason='Finance manually verified amounts',paid_days=22,lop_days=0,pay_date='2028-01-31')
            r=client.put(path,headers=hr,json=form);assert r.status_code==200,r.text
        assert client.post(future+'/transition',headers=hr,json=decision).status_code==200
        assert client.post(future+'/transition',headers=hr2,json={'action':'publish','reviewed':True}).status_code==200
        assert client.get(f'/api/payroll-v2/annual-documents/{eid}/2028/pdf',headers=staff).status_code==200
        # A second month remains hidden while draft/reviewed; a published bundle contains both months only.
        r=client.post('/api/payroll-v2/runs',headers=hr,json={'month':'2026-11'});assert r.status_code==201,r.text
        second=f'/api/payroll-v2/runs/{r.json()["id"]}'
        assert [p['month'] for p in client.get(periods,headers=hr).json()]==['2028-01','2026-10']
        path=second+f'/employees/{eid}/correction';form=client.get(path,headers=hr).json();form.update(reimbursements=125.50,reason='Finance verified reimbursement',paid_days=20,lop_days=0,pay_date='2026-11-30')
        r=client.put(path,headers=hr,json=form);assert r.status_code==200,r.text
        assert client.post(second+'/transition',headers=hr,json=decision).status_code==200
        assert len([i for i in client.get('/api/payroll-v2/payslip-archive',headers=staff).json() if i['month'].startswith('2026')])==1
        assert client.post(second+'/transition',headers=hr2,json={'action':'publish','reviewed':True}).status_code==200
        records=client.get('/api/payroll-v2/payslip-archive',headers=staff).json()
        nov=next(i for i in records if i['month']=='2026-11');assert nov['total_earnings']==nov['gross']+125.5
        assert [p['month'] for p in client.get(periods,headers=hr).json()]==['2028-01','2026-11','2026-10']
        r=client.get(bundle+'/both',headers=staff);assert r.status_code==200
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            assert set(z.namelist())=={f'payslip-{eid}-2026-{m}.{ext}' for m in ('10','11') for ext in ('pdf','docx')}
        r=client.get(annual+'/docx',headers=staff);assert r.status_code==200
        doc=Document(io.BytesIO(r.content));text=' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells);assert '2 of 12' in text
        # Future salary package edits do not affect published monthly or annual amounts.
        r=client.put(f'/api/payroll-v2/salary-packages/{eid}',headers=hr,json={'employee_id':eid,'basic':90000,'hra':10000,'allowance':10000});assert r.status_code==200,r.text
        assert client.get('/api/payroll-v2/payslip-archive',headers=staff).json()[0]['net']==67300
        # Deleting sign-in hides the current salary package and roster entry, never the archived salary.
        response=client.request('DELETE',f'/api/admin/accounts/{eid}',headers=hr,json={'confirm_code':'TEST01'})
        assert response.status_code==200,response.text
        assert eid not in {x['employee_id'] for x in client.get('/api/payroll-v2/salary-packages',headers=hr).json()}
        assert eid in {x['employee_id'] for x in client.get('/api/payroll-v2/salary-packages?include_deleted=true',headers=hr).json()}
        assert eid not in {x['id'] for x in client.get(roster,headers=hr).json()}
        deleted=next(x for x in client.get(roster+'?include_deleted=true',headers=hr).json() if x['id']==eid)
        assert deleted['deleted']==1 and deleted['has_published']==1 and deleted['active']==0
        assert client.get(monthly+'/pdf',headers=hr).status_code==200
        assert client.get(annual+'/docx',headers=hr).status_code==200
        assert client.get(monthly+'/pdf',headers=staff).status_code==401
        assert client.get(roster+'?include_deleted=true',headers=other_staff).status_code==403
print('PASS HR-only draft/reviewed monthly and annual previews; monthly payroll correction and deletion, immutable publication, private PDF/DOCX and yearly statements, employee-specific ZIP, branding upload/replace/remove/restore, concurrency, permissions and audit history')
