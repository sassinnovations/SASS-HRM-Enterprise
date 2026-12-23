"""Versioned payroll snapshot editing and private, on-demand document exports.
No payment or tax filing is performed. Published snapshots remain immutable.
"""
from __future__ import annotations
import calendar, hashlib, io, json, os, zipfile
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Literal
from xml.sax.saxutils import escape
from fastapi import Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field, model_validator
from main import app, db, current_user, require_hr, audit, rows, DB_ENGINE
from leave_rules import write_lock, lock_clause
from payslip_branding import logo_bytes, DEFAULT_LOGO

CENT=Decimal('0.01')
def D(v): return Decimal(str(v or 0)).quantize(CENT, rounding=ROUND_HALF_UP)
def total(values): return sum((D(v) for v in values), Decimal('0.00'))
def fmt(v):
    n=f'{D(v):.2f}'; left,right=n.split('.'); sign='-' if left.startswith('-') else ''; left=left.lstrip('-'); tail=left[-3:]; lead=left[:-3]; groups=[]
    while lead: groups.insert(0,lead[-2:]); lead=lead[:-2]
    return 'INR '+sign+','.join(groups+[tail])+'.'+right

def token(s): return hashlib.sha256(json.dumps(s,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def public(s): return {k:v for k,v in s.items() if k not in ('manual_base','manual_reason','manual_editor')}
def company(c):
    row=c.execute('SELECT name FROM organization_profile WHERE id=1').fetchone()
    return {'name': row['name'] if row else 'SASS Innovations', 'address':os.getenv('PAYSLIP_COMPANY_ADDRESS','Dwaraka Pride - The Headquarters, Huda Techno Enclave, Hitech City, Hyderabad, Telangana, 500081 India')}

def breakdown(s):
    if 'payslip_earnings' in s: return s['payslip_earnings'],s['payslip_deductions']
    a=s.get('period_adjustments') or {}; comp=s.get('salary_components') or {}; frac=Decimal(str(a.get('days_worked') if a.get('days_worked') is not None else 1))/Decimal(str(a.get('payable_days') or 1))
    earnings=[{'label':label,'amount':float(D(Decimal(str(comp.get(key,0)))*frac))} for key,label in [('basic','Basic'),('hra','House Rent Allowance'),('allowance','Special Allowance')]]
    if a.get('bonus'): earnings.append({'label':'Bonus / adjustment','amount':float(D(a['bonus']))})
    # Legacy snapshots rounded the gross as a whole; reconcile rounding or missing detail.
    diff=D(s['gross'])-total(x['amount'] for x in earnings)
    if diff: earnings.append({'label':'Gross reconciliation','amount':float(diff)})
    if s.get('reimbursements'): earnings.append({'label':'Reimbursements','amount':float(D(s['reimbursements']))})
    deductions=[{'label':label,'amount':float(D(s.get(key)))} for key,label in [('income_tax_tds','Income Tax / TDS'),('employee_pf','Provident Fund'),('employee_esi','ESI'),('professional_tax','Professional Tax'),('other_deductions','Other deductions')]]
    diff=D(s['deductions'])-total(x['amount'] for x in deductions)
    if diff: deductions.append({'label':'Deduction reconciliation','amount':float(diff)})
    return earnings,deductions

class Line(BaseModel):
    label:str=Field(min_length=1,max_length=70)
    amount:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    @model_validator(mode='after')
    def check(self):
        self.label=self.label.strip()
        if not self.label or any(ord(x)<32 for x in self.label): raise ValueError('Enter a valid component label')
        return self

class Correction(BaseModel):
    expected_token:str=Field(pattern=r'^[a-f0-9]{64}$')
    basic:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    hra:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    allowance:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    extra_earnings:list[Line]=Field(default_factory=list,max_length=10)
    reimbursements:Decimal=Field(default=0,ge=0,le=10000000,max_digits=10,decimal_places=2)
    employee_pf:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    employee_esi:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    professional_tax:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    income_tax_tds:Decimal=Field(ge=0,le=10000000,max_digits=10,decimal_places=2)
    extra_deductions:list[Line]=Field(default_factory=list,max_length=10)
    employer_pf:Decimal=Field(default=0,ge=0,le=10000000,max_digits=10,decimal_places=2)
    employer_esi:Decimal=Field(default=0,ge=0,le=10000000,max_digits=10,decimal_places=2)
    paid_days:int=Field(ge=0,le=31)
    lop_days:int=Field(ge=0,le=31)
    pay_date:date|None=None
    reason:str=Field(min_length=8,max_length=300)
    @model_validator(mode='after')
    def check(self):
        self.reason=self.reason.strip()
        if len(self.reason)<8: raise ValueError('Provide a correction reason')
        for lines,reserved in [(self.extra_earnings,['basic','house rent allowance','special allowance','reimbursements']),(self.extra_deductions,['income tax / tds','provident fund','esi','professional tax'])]:
            labels=[x.label.casefold() for x in lines]
            if len(set(labels))!=len(labels) or set(labels)&set(reserved):raise ValueError('Custom component labels must be unique and not reuse standard labels')
        return self

def edit_view(s):
    earn,ded=breakdown(s); a=s.get('period_adjustments') or {}
    vals={k:float(D(s.get(k))) for k in ('reimbursements','employee_pf','employee_esi','professional_tax','income_tax_tds','employer_pf','employer_esi')}
    labels=['Basic','House Rent Allowance','Special Allowance']
    vals.update({k:next((x['amount'] for x in earn if x['label']==l),0) for k,l in zip(('basic','hra','allowance'),labels)})
    vals['extra_earnings']=[x for x in earn if x['label'] not in labels+['Reimbursements'] and x['amount']!=0]
    vals['extra_deductions']=[x for x in ded if x['label'] not in ['Income Tax / TDS','Provident Fund','ESI','Professional Tax'] and x['amount']!=0]
    month=s['month']; days=calendar.monthrange(*map(int,month.split('-')))[1]
    paid=s.get('paid_days',a.get('days_worked')); payable=a.get('payable_days'); vals.update(paid_days=paid if paid is not None else days,lop_days=s.get('lop_days',max(0,(payable or days)-(paid if paid is not None else days))),pay_date=s.get('pay_date'),expected_token=token(s),reason='',has_manual_correction='manual_base' in s)
    return vals

@app.get('/api/payroll-v2/runs/{run_id}/employees/{employee_id}/correction')
def correction_view(run_id:int,employee_id:int,user=Depends(require_hr)):
    with db() as c:
        r=c.execute('SELECT i.data_json,r.status FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE i.run_id=? AND i.employee_id=?',(run_id,employee_id)).fetchone()
        if not r: raise HTTPException(404,'Employee payroll record not found')
        if r['status']!='Draft': raise HTTPException(409,'Only draft payroll can be edited; reopen a reviewed run first')
        return edit_view(json.loads(r['data_json']))

@app.put('/api/payroll-v2/runs/{run_id}/employees/{employee_id}/correction')
def correct_employee(run_id:int,employee_id:int,body:Correction,user=Depends(require_hr)):
    from payroll_plus import _record_run_event, _snapshot_for_period
    with db() as c:
        write_lock(c,DB_ENGINE)
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?'+lock_clause(DB_ENGINE),(run_id,)).fetchone()
        if not run: raise HTTPException(404,'Payroll run not found')
        if run['status']!='Draft': raise HTTPException(409,'Published payroll is immutable; only draft payroll can be edited')
        r=c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? AND employee_id=?'+lock_clause(DB_ENGINE),(run_id,employee_id)).fetchone()
        if not r: raise HTTPException(404,'Employee payroll record not found')
        old=json.loads(r['data_json'])
        if token(old)!=body.expected_token: raise HTTPException(409,'Payroll record changed; reload before editing')
        base=old.get('manual_base',old)
        current=next((s for s in _snapshot_for_period(c,run['month'],manual_only=run['ruleset_version']=='MANUAL-verified') if s['employee_id']==employee_id),None)
        if current!=base: raise HTTPException(409,'Source salary or adjustments changed; recalculate before editing')
        days=calendar.monthrange(*map(int,run['month'].split('-')))[1]
        if body.paid_days+body.lop_days>days: raise HTTPException(422,'Paid and LOP days exceed calendar days')
        def line(label,value): return {'label':label,'amount':float(D(value))}
        earn=[line('Basic',body.basic),line('House Rent Allowance',body.hra),line('Special Allowance',body.allowance)]+[line(x.label,x.amount) for x in body.extra_earnings]
        gross=total(x['amount'] for x in earn)
        if body.reimbursements: earn.append(line('Reimbursements',body.reimbursements))
        ded=[line('Income Tax / TDS',body.income_tax_tds),line('Provident Fund',body.employee_pf),line('ESI',body.employee_esi),line('Professional Tax',body.professional_tax)]+[line(x.label,x.amount) for x in body.extra_deductions]
        deductions=total(x['amount'] for x in ded); net=gross+D(body.reimbursements)-deductions
        if net<0: raise HTTPException(422,'Deductions exceed earnings')
        s={**base,'manual_base':base,'manual_reason':body.reason,'manual_editor':user['id'],'payslip_earnings':earn,'payslip_deductions':ded,'paid_days':body.paid_days,'lop_days':body.lop_days,'pay_date':body.pay_date.isoformat() if body.pay_date else None,'gross':float(gross),'deductions':float(deductions),'net':float(net),'other_deductions':float(total(x.amount for x in body.extra_deductions)),'employer_total_estimate':float(gross+D(body.reimbursements)+D(body.employer_pf)+D(body.employer_esi))}
        s.pop('manual_entry_required',None)
        s['disclaimer']='Manually entered amounts; finance review and publication required. No bank transfer or statutory filing is confirmed.'
        s['tds_mode']='manual'
        s.update({k:float(D(getattr(body,k))) for k in ('reimbursements','employee_pf','employee_esi','professional_tax','income_tax_tds','employer_pf','employer_esi')})
        c.execute('UPDATE pay_items_v2 SET data_json=? WHERE run_id=? AND employee_id=?',(json.dumps(s),run_id,employee_id))
        _record_run_event(c,run_id,user['id'],'employee_correction',body.reason,{'employee_id':employee_id,'previous':old,'updated':public(s)})
        audit(c,user['id'],'payroll.employee_correction',f'run:{run_id}/employee:{employee_id}')
        return {'message':'Draft payslip corrected; finance review required','item':public(s)}

class DiscardCorrection(BaseModel):
    expected_token:str=Field(pattern=r'^[a-f0-9]{64}$')
    confirm:Literal['DELETE']
    reason:str=Field(min_length=8,max_length=300)
    @model_validator(mode='after')
    def validate_reason(self):
        self.reason=self.reason.strip()
        if len(self.reason)<8:raise ValueError('Enter a reason of at least 8 characters')
        return self

@app.delete('/api/payroll-v2/runs/{run_id}/employees/{employee_id}/correction')
def discard_correction(run_id:int,employee_id:int,body:DiscardCorrection,user=Depends(require_hr)):
    from payroll_plus import _record_run_event, _snapshot_for_period
    with db() as c:
        write_lock(c,DB_ENGINE)
        run=c.execute('SELECT * FROM pay_runs_v2 WHERE id=?'+lock_clause(DB_ENGINE),(run_id,)).fetchone()
        if not run:raise HTTPException(404,'Payroll run not found')
        if run['status']!='Draft':raise HTTPException(409,'Only draft corrections may be discarded')
        record=c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? AND employee_id=?'+lock_clause(DB_ENGINE),(run_id,employee_id)).fetchone()
        if not record:raise HTTPException(404,'Employee payroll record not found')
        old=json.loads(record['data_json'])
        if token(old)!=body.expected_token:raise HTTPException(409,'Payroll record changed; reload before deleting the correction')
        if 'manual_base' not in old:raise HTTPException(409,'No manual correction to delete')
        base=old['manual_base']
        current=next((s for s in _snapshot_for_period(c,run['month'],manual_only=run['ruleset_version']=='MANUAL-verified') if s['employee_id']==employee_id),None)
        if current!=base:raise HTTPException(409,'Source salary or adjustments changed; recalculate the draft first')
        c.execute('UPDATE pay_items_v2 SET data_json=? WHERE run_id=? AND employee_id=?',(json.dumps(base),run_id,employee_id))
        _record_run_event(c,run_id,user['id'],'employee_correction_deleted',body.reason,{'employee_id':employee_id,'previous':old,'restored':public(base)})
        audit(c,user['id'],'payroll.employee_correction_deleted',f'run:{run_id}/employee:{employee_id}')
        return {'message':'Manual correction deleted; original draft restored. Finance review required.','item':public(base)}

# Private archive queries always use immutable published snapshots; no legacy or draft leakage.
def archive(c,employee_id,year=None):
    sql="SELECT r.month,r.published_at,i.data_json FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE i.employee_id=? AND r.status='Published'"; args=[employee_id]
    if year is not None: sql+=' AND r.month>=? AND r.month<=?'; args.extend([f'{year}-01',f'{year}-12'])
    result=[]
    for row in rows(c.execute(sql+' ORDER BY r.month',args)):
        s=public(json.loads(row['data_json'])); s['month']=row['month']; s['published_at']=row['published_at']; s.setdefault('company',company(c)); result.append(s)
    return result

def own_or_hr(user,employee_id):
    if user['role']!='admin' and employee_id!=user['id']: raise HTTPException(403,'Only your own published salary documents are available')

@app.get('/api/payroll-v2/payslip-archive')
def archive_index(employee_id:int|None=None,user=Depends(current_user)):
    employee_id=employee_id if employee_id is not None else user['id']; own_or_hr(user,employee_id)
    with db() as c:
        result=[]
        for s in archive(c,employee_id):
            item={k:s.get(k) for k in ('employee_id','employee_name','code','month','currency','gross','deductions','net','pay_date','published_at')}
            item['reimbursements']=float(D(s.get('reimbursements')))
            item['total_earnings']=float(D(s['gross'])+D(s.get('reimbursements')))
            result.append(item)
        return Response(json.dumps(result),media_type='application/json',headers={'Cache-Control':'no-store, private'})

@app.get('/api/payroll-v2/payslip-employees')
def archive_employees(include_deleted:bool=False,user=Depends(require_hr)):
    # A roster is not a payroll archive: employees must be selectable even before
    # their first published run. Preserve access to historical former employees.
    with db() as c:
        people=rows(c.execute("""SELECT e.id,e.code,e.name,e.department,CASE WHEN e.account_deleted_at IS NULL THEN 0 ELSE 1 END AS deleted,
            CASE WHEN published.employee_id IS NULL THEN 0 ELSE 1 END AS has_published,
            CASE WHEN e.account_deleted_at IS NOT NULL OR e.account_active=0 THEN 0 ELSE 1 END AS active
            FROM employees e LEFT JOIN (
                SELECT DISTINCT i.employee_id FROM pay_items_v2 i
                JOIN pay_runs_v2 r ON r.id=i.run_id WHERE r.status='Published'
            ) published ON published.employee_id=e.id
            WHERE e.account_deleted_at IS NULL OR (?=1 AND published.employee_id IS NOT NULL)
            ORDER BY e.name,e.code,e.id""",(int(include_deleted),)))
    return Response(json.dumps(people),media_type='application/json',headers={'Cache-Control':'no-store, private'})

@app.get('/api/payroll-v2/payslip-archive-status/{employee_id}')
def archive_status(employee_id:int,include_preview:bool=False,user=Depends(require_hr)):
    # HR-only lifecycle metadata. Explicit opt-in returns only saved draft/reviewed summary fields.
    with db() as c:
        person=c.execute("SELECT id FROM employees WHERE id=? AND (account_deleted_at IS NULL OR EXISTS (SELECT 1 FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE i.employee_id=employees.id AND r.status='Published'))",(employee_id,)).fetchone()
        if not person:raise HTTPException(404,'Employee not available in payslip archive')
        records=rows(c.execute("""SELECT r.id AS run_id,r.month,r.status,
            CASE WHEN i.employee_id IS NULL THEN 0 ELSE 1 END AS included, i.data_json
            FROM pay_runs_v2 r LEFT JOIN pay_items_v2 i ON i.run_id=r.id AND i.employee_id=?
            ORDER BY r.month DESC""",(employee_id,)))
        for row in records:
            raw=row.pop('data_json')
            if include_preview and row['status'] in ('Draft','Reviewed') and raw is not None:
                snap=json.loads(raw)
                row['preview']={'pay_date':snap.get('pay_date'), 'total_earnings':float(D(snap['gross'])+D(snap.get('reimbursements'))), 'deductions':float(D(snap['deductions'])), 'net':float(D(snap['net'])), 'manual_entry_required':bool(snap.get('manual_entry_required'))}
    return Response(json.dumps(records),media_type='application/json',headers={'Cache-Control':'no-store, private'})

ONES=['','One','Two','Three','Four','Five','Six','Seven','Eight','Nine','Ten','Eleven','Twelve','Thirteen','Fourteen','Fifteen','Sixteen','Seventeen','Eighteen','Nineteen']; TENS=['','','Twenty','Thirty','Forty','Fifty','Sixty','Seventy','Eighty','Ninety']
def words(n):
    if n<20:return ONES[n]
    if n<100:return TENS[n//10]+(' '+ONES[n%10] if n%10 else '')
    for value,label in [(10000000,'Crore'),(100000,'Lakh'),(1000,'Thousand'),(100,'Hundred')]:
        if n>=value:return words(n//value)+' '+label+(' '+words(n%value) if n%value else '')
    return ''
def amount_words(v):
    value=D(v); integer=int(value); paise=int((value-integer)*100)
    return 'Indian Rupees '+(words(integer) or 'Zero')+(' and '+words(paise)+' Paise' if paise else '')+' Only'
def month_label(s): return date.fromisoformat(s['month']+'-01').strftime('%B %Y')
def details(s):
    a=s.get('period_adjustments') or {}; paid=s.get('paid_days',a.get('days_worked')); payable=a.get('payable_days'); lop=s.get('lop_days',payable-paid if payable is not None and paid is not None else None)
    return [('Employee Name',s['employee_name']),('Employee ID',s['code']),('Pay Period',month_label(s)),('Pay Date',s.get('pay_date') or 'Not recorded'),('Paid Days',str(paid) if paid is not None else 'Not recorded'),('LOP Days',str(lop) if lop is not None else 'Not recorded')]

def document_model(items,year=None,preview=False):
    s=items[-1]; monthly=year is None; company=s['company']; subtitle=month_label(s) if monthly else str(year)+' | Calendar year'
    if monthly:
        earn,ded=breakdown(s); n=max(len(earn),len(ded)); table=[]
        for i in range(n):
            e=earn[i] if i<len(earn) else None; d=ded[i] if i<len(ded) else None
            table.append([e['label'] if e else '',fmt(e['amount']) if e else '',d['label'] if d else '',fmt(d['amount']) if d else ''])
        table.append(['Total earnings incl. reimbursements',fmt(D(s['gross'])+D(s.get('reimbursements'))),'Total deductions',fmt(s['deductions'])]); columns=['EARNINGS','AMOUNT','DEDUCTIONS','AMOUNT']; info=details(s); net=D(s['net'])
    else:
        by_month={x['month']:x for x in items}; table=[]
        for month in range(1,13):
            key=f'{year}-{month:02}'; r=by_month.get(key)
            table.append([calendar.month_name[month]+(' ('+r['preview_run_status']+')' if preview and r else ''),fmt(D(r['gross'])+D(r.get('reimbursements'))) if r else ('No snapshot' if preview else 'Not published'),fmt(r['deductions']) if r else '—',fmt(r['net']) if r else '—'])
        net=total(x['net'] for x in items); table.append(['Total saved snapshots' if preview else 'Total published',fmt(total(D(x['gross'])+D(x.get('reimbursements')) for x in items)),fmt(total(x['deductions'] for x in items)),fmt(net)])
        columns=['MONTH','EARNINGS','DEDUCTIONS','NET PAY']; info=[('Employee Name',s['employee_name']),('Employee ID',s['code']),('Year',str(year)),('Saved months' if preview else 'Published months',f'{len(items)} of 12')]
    return company,subtitle,info,columns,table,net

_DEFAULT=object()
def render(items,kind,year=None,logo=_DEFAULT,preview_status=None):
    if logo is _DEFAULT:logo=DEFAULT_LOGO.read_bytes() if DEFAULT_LOGO.exists() else None
    if logo:
        from PIL import Image as PillowImage
        with PillowImage.open(io.BytesIO(logo)) as im: lw,lh=im.size
        scale=56/max(lw,lh); logo_width,logo_height=lw*scale,lh*scale
    company,subtitle,info,cols,table,net=document_model(items,year,preview=bool(preview_status)); title='Monthly Payslip' if year is None else 'Annual Salary Statement'; footer='System-generated payroll statement. Not proof of bank payment or statutory filing.'
    preview_notice=None
    if preview_status:
        preview_notice=f'{preview_status.upper()} - HR PREVIEW - NOT AN OFFICIAL PAYSLIP'
        title='Payslip Preview' if year is None else 'Annual Salary Preview'; footer=preview_notice+'. Saved provisional amounts; not approved for payment or employee release.'
        if any(item.get('manual_entry_required') for item in items): footer+=' Manual salary entry still required for one or more saved months.'
    if kind=='pdf':
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
        from reportlab.lib.enums import TA_RIGHT
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image
        out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=36,leftMargin=36,topMargin=32,bottomMargin=35,title=title)
        styles=getSampleStyleSheet(); navy=colors.HexColor('#18283D'); pale=colors.HexColor('#EAF7EE'); grey=colors.HexColor('#F1F3F6')
        base=ParagraphStyle('PayBase',fontName='Helvetica',fontSize=9,leading=13,textColor=navy,spaceAfter=0); bold=ParagraphStyle('PayBold',parent=base,fontName='Helvetica-Bold'); heading=ParagraphStyle('PayHeading',parent=bold,fontSize=16,leading=20); small=ParagraphStyle('PaySmall',parent=base,fontSize=8,leading=11,textColor=colors.HexColor('#526174')); right=ParagraphStyle('PayRight',parent=base,alignment=TA_RIGHT); big=ParagraphStyle('PayNet',parent=bold,fontSize=18,leading=23)
        def p(v,style=base): return Paragraph(escape(str(v)),style)
        def tab(data,widths,commands):
            t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1 if data and len(data)>4 else 0); t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]+commands));return t
        w=doc.width; brand=[p(company['name'],heading),p(company['address'],small)]; logo_image=Image(io.BytesIO(logo),width=logo_width,height=logo_height) if logo else ''
        story=[tab([[logo_image,brand,[p(title,right),p(subtitle,bold)]]],[74,w-214,140],[('LINEBELOW',(0,0),(-1,-1),0.7,colors.HexColor('#CBD3DC'))]),Spacer(1,16),p('EMPLOYEE SUMMARY',bold),Spacer(1,6)]
        info_rows=[[p(k,small),p(v)] for k,v in info]; summary=tab(info_rows,[100,w-100],[]); story.extend([summary,Spacer(1,10),tab([[p('TOTAL NET PAYABLE',bold),p(fmt(net),big)]],[w*.48,w*.52],[('BACKGROUND',(0,0),(-1,-1),pale)]),Spacer(1,18)])
        widths=[w*.30,w*.20,w*.30,w*.20] if year is None else [w*.25,w*.25,w*.25,w*.25]
        data=[[p(x,bold) for x in cols]]+[[p(x,bold if i==len(table)-1 else (right if (j in (1,3) or year is not None and j>0) else base)) for j,x in enumerate(r)] for i,r in enumerate(table)]
        story.extend([tab(data,widths,[('BACKGROUND',(0,0),(-1,0),grey),('BACKGROUND',(0,-1),(-1,-1),grey),('LINEBELOW',(0,0),(-1,0),0.5,colors.HexColor('#CBD3DC'))]),Spacer(1,14),p('Amount in words: '+amount_words(net),small),Spacer(1,13),p(footer,small)])
        if year is not None: story.append(p('Missing months are not included in totals. This is not Form 16.',small))
        def mark_preview(canvas,document):
            if preview_notice:
                canvas.saveState();canvas.setFillColor(colors.HexColor('#A5233A'));canvas.setFont('Helvetica-Bold',9)
                canvas.drawCentredString(A4[0]/2,20,preview_notice);canvas.restoreState()
        doc.build(story,onFirstPage=mark_preview,onLaterPages=mark_preview); return out.getvalue()
    from docx import Document
    from docx.shared import Inches,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    doc=Document(); sec=doc.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69);sec.top_margin=sec.bottom_margin=Inches(.55);sec.left_margin=sec.right_margin=Inches(.55)
    if preview_notice:
        p=sec.header.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run(preview_notice);r.bold=True;r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string('A5233A')
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10);normal.font.color.rgb=RGBColor.from_string('18283D');normal.paragraph_format.space_after=Pt(3)
    def shade(cell,fill):
        sh=OxmlElement('w:shd');sh.set(qn('w:fill'),fill);cell._tc.get_or_add_tcPr().append(sh)
    def setcell(cell,text,bold=False,right=False):
        cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;p=cell.paragraphs[0];p.paragraph_format.space_before=Pt(3);p.paragraph_format.space_after=Pt(3);p.alignment=WD_ALIGN_PARAGRAPH.RIGHT if right else WD_ALIGN_PARAGRAPH.LEFT;r=p.add_run(str(text));r.bold=bold
    header=doc.add_table(rows=1,cols=3);header.alignment=WD_TABLE_ALIGNMENT.CENTER;header.autofit=False
    for c,width in zip(header.columns,[1.0,4.1,2.0]):c.width=Inches(width)
    if logo:header.cell(0,0).paragraphs[0].add_run().add_picture(io.BytesIO(logo),width=Pt(logo_width),height=Pt(logo_height))
    p=header.cell(0,1).paragraphs[0];r=p.add_run(company['name']);r.bold=True;r.font.size=Pt(16);header.cell(0,1).add_paragraph(company['address']);setcell(header.cell(0,2),title+'\n'+subtitle,True,True)
    doc.add_paragraph('EMPLOYEE SUMMARY').runs[0].bold=True
    t=doc.add_table(rows=0,cols=2)
    for k,v in info: cells=t.add_row().cells;setcell(cells[0],k);setcell(cells[1],v,True)
    netrow=doc.add_table(rows=1,cols=2);setcell(netrow.cell(0,0),'TOTAL NET PAYABLE',True);setcell(netrow.cell(0,1),fmt(net),True,True)
    for c in netrow.rows[0].cells:shade(c,'EAF7EE')
    doc.add_paragraph('')
    t=doc.add_table(rows=0,cols=4);t.autofit=False
    for col,width in zip(t.columns,[2.12,1.43,2.12,1.43] if year is None else [1.78]*4):col.width=Inches(width)
    for i,row in enumerate([cols]+table):
        cells=t.add_row().cells
        for j,v in enumerate(row):setcell(cells[j],v,i in (0,len(table)),j in (1,3) or year is not None and j>0)
        if i in (0,len(table)):
            for cell in cells:shade(cell,'F1F3F6')
        trPr=t.rows[-1]._tr.get_or_add_trPr();trPr.append(OxmlElement('w:cantSplit'))
        if i==0:trPr.append(OxmlElement('w:tblHeader'))
    doc.add_paragraph('Amount in words: '+amount_words(net));doc.add_paragraph(footer)
    if year is not None:doc.add_paragraph('Missing months are not included in totals. This is not Form 16.')
    out=io.BytesIO();doc.save(out);return out.getvalue()

def download(data,filename,kind):
    media={'pdf':'application/pdf','docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','zip':'application/zip'}[kind]
    return Response(data,media_type=media,headers={'Content-Disposition':f'attachment; filename="{filename}"','Cache-Control':'no-store, private','X-Content-Type-Options':'nosniff'})

@app.get('/api/payroll-v2/payslip-documents/{employee_id}/{month}/{kind}')
def monthly_doc(employee_id:int,month:str,kind:Literal['pdf','docx'],user=Depends(current_user)):
    own_or_hr(user,employee_id)
    with db() as c:
        items=[s for s in archive(c,employee_id) if s['month']==month]
        logo=logo_bytes(c)
    if not items: raise HTTPException(404,'No published payslip for this employee and month')
    return download(render(items,kind,logo=logo),f'payslip-{employee_id}-{month}.{kind}',kind)

@app.get('/api/payroll-v2/runs/{run_id}/employees/{employee_id}/preview-document/{kind}')
def preview_doc(run_id:int,employee_id:int,kind:Literal['pdf','docx'],user=Depends(require_hr)):
    # Never fall back to a calculated or different employee's record. Only the saved snapshot.
    with db() as c:
        row=c.execute('SELECT r.month,r.status,i.data_json FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE r.id=? AND i.employee_id=?',(run_id,employee_id)).fetchone()
        if not row: raise HTTPException(404,'Employee payroll record not found')
        if row['status'] not in ('Draft','Reviewed'): raise HTTPException(409,'Payroll is no longer unpublished; refresh the archive for official downloads')
        item=public(json.loads(row['data_json']));item['month']=row['month'];item.setdefault('company',company(c));logo=logo_bytes(c)
    return download(render([item],kind,logo=logo,preview_status=row['status']),f'{row["status"].lower()}-preview-{employee_id}-{row["month"]}.{kind}',kind)

@app.get('/api/payroll-v2/annual-preview-documents/{employee_id}/{year}/{kind}')
def annual_preview_doc(employee_id:int,year:int,kind:Literal['pdf','docx'],user=Depends(require_hr)):
    if not 1900<=year<=9999:raise HTTPException(422,'Invalid calendar year')
    with db() as c:
        records=rows(c.execute("SELECT r.month,r.status,i.data_json FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE i.employee_id=? AND r.month>=? AND r.month<=? AND r.status IN ('Draft','Reviewed','Published') ORDER BY r.month",(employee_id,f'{year}-01',f'{year}-12')))
        if not any(r['status']!='Published' for r in records):raise HTTPException(404,'No unpublished snapshots in this year; use published annual downloads')
        items=[]
        for r in records:
            item=public(json.loads(r['data_json']));item['month']=r['month'];item['preview_run_status']=r['status'];item.setdefault('company',company(c));items.append(item)
        logo=logo_bytes(c)
    return download(render(items,kind,year,logo=logo,preview_status='Provisional'),f'annual-preview-{employee_id}-{year}.{kind}',kind)

@app.get('/api/payroll-v2/annual-documents/{employee_id}/{year}/{kind}')
def annual_doc(employee_id:int,year:int,kind:Literal['pdf','docx'],user=Depends(current_user)):
    own_or_hr(user,employee_id)
    if not 1900<=year<=9999: raise HTTPException(422,'Invalid calendar year')
    with db() as c:
        items=archive(c,employee_id,year); logo=logo_bytes(c)
    if not items: raise HTTPException(404,'No published payroll records for this year')
    return download(render(items,kind,year,logo=logo),f'annual-salary-{employee_id}-{year}.{kind}',kind)

@app.get('/api/payroll-v2/runs/{run_id}/payslip-bundle/{kind}')
def bulk_doc(run_id:int,kind:Literal['pdf','docx','both'],user=Depends(require_hr)):
    with db() as c:
        run=c.execute("SELECT month FROM pay_runs_v2 WHERE id=? AND status='Published'",(run_id,)).fetchone()
        if not run:raise HTTPException(404,'Published payroll run not found')
        records=rows(c.execute('SELECT data_json FROM pay_items_v2 WHERE run_id=? ORDER BY employee_id LIMIT 501',(run_id,)))
        if len(records)>500:raise HTTPException(413,'Bulk export supports up to 500 employees; use individual downloads')
        brand=company(c); logo=logo_bytes(c)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for r in records:
            s=public(json.loads(r['data_json']));s.setdefault('company',brand)
            for ext in ('pdf','docx') if kind=='both' else (kind,):z.writestr(f'payslip-{s["employee_id"]}-{run["month"]}.{ext}',render([s],ext,logo=logo))
    return download(out.getvalue(),f'payslips-{run["month"]}.zip','zip')

@app.get('/api/payroll-v2/annual-payslip-bundle/{year}/{kind}')
def annual_bulk(year:int,kind:Literal['pdf','docx','both'],user=Depends(require_hr)):
    if not 1900<=year<=9999:raise HTTPException(422,'Invalid calendar year')
    with db() as c:
        records=rows(c.execute("SELECT DISTINCT i.employee_id FROM pay_items_v2 i JOIN pay_runs_v2 r ON r.id=i.run_id WHERE r.status='Published' AND r.month>=? AND r.month<=? ORDER BY i.employee_id LIMIT 501",(f'{year}-01',f'{year}-12')))
        if not records:raise HTTPException(404,'No published payroll in this year')
        if len(records)>500:raise HTTPException(413,'Bulk export supports up to 500 employees; use individual downloads')
        groups=[(r['employee_id'],archive(c,r['employee_id'],year)) for r in records]
        logo=logo_bytes(c)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for eid,items in groups:
            for ext in ('pdf','docx') if kind=='both' else (kind,):z.writestr(f'annual-salary-{eid}-{year}.{ext}',render(items,ext,year,logo=logo))
    return download(out.getvalue(),f'annual-salaries-{year}.zip','zip')


@app.get('/api/payroll-v2/payslip-archive-periods')
def archive_periods(user=Depends(require_hr)):
    with db() as c:
        records=rows(c.execute("SELECT r.id AS run_id,r.month,COUNT(i.employee_id) AS employee_count FROM pay_runs_v2 r JOIN pay_items_v2 i ON i.run_id=r.id WHERE r.status='Published' GROUP BY r.id,r.month ORDER BY r.month DESC"))
    return Response(json.dumps(records),media_type='application/json',headers={'Cache-Control':'no-store, private'})

@app.get('/api/payroll-v2/employee-payslip-bundle/{employee_id}/{year}/{kind}')
def employee_monthly_bundle(employee_id:int,year:int,kind:Literal['pdf','docx','both'],user=Depends(current_user)):
    own_or_hr(user,employee_id)
    if not 1900<=year<=9999:raise HTTPException(422,'Invalid calendar year')
    with db() as c:
        items=archive(c,employee_id,year); logo=logo_bytes(c)
    if not items:raise HTTPException(404,'No published payroll records for this year')
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for item in items:
            for ext in ('pdf','docx') if kind=='both' else (kind,):
                z.writestr(f'payslip-{employee_id}-{item["month"]}.{ext}',render([item],ext,logo=logo))
    return download(out.getvalue(),f'monthly-payslips-{employee_id}-{year}.zip','zip')
