"""Organization-wide payslip branding; a dedicated compensation settings record.
Row 1 is the existing compensation workflow guidance; row 2 is reserved solely
for payslip branding. No salary snapshots or employee files are modified.
"""
import base64, binascii, hashlib, io, json, secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from PIL import Image, ImageOps
from main import app, db, require_hr, audit, DB_ENGINE
from leave_rules import write_lock, lock_clause

BRAND_SETTINGS_ID=2
DEFAULT_LOGO=Path(__file__).with_name('payslip_brand.png')
MAX_INPUT=2*1024*1024
MAX_PNG=1024*1024
INITIAL={'mode':'default','revision':'initial','image_base64':None}

def read_brand(c, locked=False):
    row=c.execute('SELECT settings_json,updated_at FROM compensation_workflow_settings WHERE id=?'+(lock_clause(DB_ENGINE) if locked else ''),(BRAND_SETTINGS_ID,)).fetchone()
    if not row:return {**INITIAL,'updated_at':None}
    return {**json.loads(row['settings_json']),'updated_at':row['updated_at']}

def effective_logo(state):
    if state['mode']=='none':return None
    if state['mode']=='default':return DEFAULT_LOGO.read_bytes() if DEFAULT_LOGO.exists() else None
    return base64.b64decode(state['image_base64'],validate=True)

def logo_bytes(c):return effective_logo(read_brand(c))

def view(state):
    image=effective_logo(state)
    return {'mode':state['mode'],'revision':state['revision'],'updated_at':state['updated_at'],
            'preview_base64':base64.b64encode(image).decode('ascii') if image else None,
            'sha256':hashlib.sha256(image).hexdigest() if image else None}

class BrandChange(BaseModel):
    expected_revision:str=Field(min_length=1,max_length=64)
    mode:Literal['default','custom']
    image_base64:str|None=Field(default=None,max_length=4*((MAX_INPUT+2)//3))
    @model_validator(mode='after')
    def check(self):
        if (self.mode=='custom') != bool(self.image_base64):raise ValueError('Select an image for custom branding only')
        return self

class BrandRemove(BaseModel):
    expected_revision:str=Field(min_length=1,max_length=64)
    confirm:Literal['DELETE']

def normalize(value):
    try:
        raw=base64.b64decode(value,validate=True)
        if not raw or len(raw)>MAX_INPUT:raise ValueError('Upload up to 2 MB')
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ('PNG','JPEG') or getattr(im,'n_frames',1)!=1:raise ValueError('Use a single PNG or JPEG image')
            if not (16<=im.width<=4096 and 16<=im.height<=4096 and im.width*im.height<=8_000_000):raise ValueError('Invalid image dimensions')
            im.verify()
        with Image.open(io.BytesIO(raw)) as im:
            im=ImageOps.exif_transpose(im).convert('RGBA'); im.thumbnail((1024,1024),Image.Resampling.LANCZOS)
            # Strip uploaded metadata and flatten transparency to white for both document formats.
            clean=Image.new('RGB',im.size,'white');clean.paste(im,mask=im.getchannel('A'))
            out=io.BytesIO();clean.save(out,format='PNG',optimize=True)
            if out.tell()>MAX_PNG:raise ValueError('Image is too detailed; use a smaller logo')
        return base64.b64encode(out.getvalue()).decode('ascii')
    except (ValueError, OSError, SyntaxError, binascii.Error, Image.DecompressionBombError) as exc:
        raise HTTPException(422,'Invalid logo. Use PNG or JPEG, up to 2 MB, with dimensions 16–4096 pixels and at most 8 million pixels. Reduce image size if necessary.') from exc

def change(mode,image,expected,user):
    with db() as c:
        write_lock(c,DB_ENGINE)
        now=datetime.now(timezone.utc).isoformat()
        # The singleton insert serializes initial concurrent writes on MySQL;
        # the existing row is never overwritten by this insert.
        c.execute('INSERT OR IGNORE INTO compensation_workflow_settings(id,settings_json,updated_at,updated_by) VALUES(?,?,?,?)',(BRAND_SETTINGS_ID,json.dumps(INITIAL),now,user['id']))
        old=read_brand(c,locked=True)
        if old['revision']!=expected:raise HTTPException(409,'Logo settings changed. Refresh before saving again.')
        state={'mode':mode,'image_base64':image,'revision':secrets.token_hex(16)}
        c.execute('UPDATE compensation_workflow_settings SET settings_json=?,updated_at=?,updated_by=? WHERE id=?',(json.dumps(state,separators=(',',':')),now,user['id'],BRAND_SETTINGS_ID))
        audit(c,user['id'],'payroll.branding.'+{'custom':'uploaded','none':'removed','default':'restored'}[mode],'compensation_settings:2','Logo appearance only; salary records unchanged')
        return view({**state,'updated_at':now})

@app.get('/api/payroll-v2/branding')
def branding_get(user=Depends(require_hr)):
    with db() as c:return view(read_brand(c))

@app.put('/api/payroll-v2/branding')
def branding_put(body:BrandChange,user=Depends(require_hr)):
    return change(body.mode,normalize(body.image_base64) if body.mode=='custom' else None,body.expected_revision,user)

@app.delete('/api/payroll-v2/branding')
def branding_delete(body:BrandRemove,user=Depends(require_hr)):
    return change('none',None,body.expected_revision,user)
