"""Enrollment-scoped, self-reported unit progress; production persistence uses MySQL."""
from datetime import datetime, timezone
from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from main import app, db, DB_ENGINE, current_user, rows, audit
from leave_rules import write_lock, lock_clause

class ProgressBody(BaseModel):
    model_config=ConfigDict(extra='forbid')
    progress_percent: int=Field(ge=0,le=100,strict=True)

def enrollment(c,enrollment_id,user,lock=False):
    initial=c.execute('SELECT id,employee_id,course_id,status FROM enrollments WHERE id=?',(enrollment_id,)).fetchone()
    if not initial or (initial['employee_id']!=user['id'] and user['role']!='admin'):
        raise HTTPException(404,'Enrollment not found')
    if not lock: return initial
    # Same order as course unit editor and enrollment completion endpoint.
    if not c.execute('SELECT id FROM courses WHERE id=?'+lock_clause(DB_ENGINE),(initial['course_id'],)).fetchone():
        raise HTTPException(404,'Course not found')
    current=c.execute('SELECT id,employee_id,course_id,status FROM enrollments WHERE id=?'+lock_clause(DB_ENGINE),(enrollment_id,)).fetchone()
    if not current or current['course_id']!=initial['course_id'] or (current['employee_id']!=user['id'] and user['role']!='admin'):
        raise HTTPException(404,'Enrollment not found')
    return current

def unit_rows(c,item,lock=False):
    return rows(c.execute('''SELECT u.id AS unit_id,u.unit_no,u.unit_title,u.estimated_minutes,u.required_flag,
        COALESCE(p.progress_percent,0) AS progress_percent,p.completed_at,p.last_viewed_at
        FROM training_course_learning_units u LEFT JOIN training_enrollment_unit_progress p
        ON p.unit_id=u.id AND p.enrollment_id=? WHERE u.course_id=? ORDER BY u.unit_no,u.id'''+(lock_clause(DB_ENGINE) if lock else ''),(item['id'],item['course_id'])))

@app.get('/api/training/enrollments/{enrollment_id}/units')
def get_unit_progress(enrollment_id:int,user=Depends(current_user)):
    with db() as c:
        item=enrollment(c,enrollment_id,user)
        return {'enrollment_id':item['id'],'status':item['status'],'units':unit_rows(c,item)}

@app.put('/api/training/enrollments/{enrollment_id}/units/{unit_id}')
def set_unit_progress(enrollment_id:int,unit_id:int,body:ProgressBody,user=Depends(current_user)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        item=enrollment(c,enrollment_id,user,True)
        if item['status']=='Completed': raise HTTPException(409,'Completed enrollment is locked; reopen it before editing progress')
        if not c.execute('SELECT id FROM training_course_learning_units WHERE id=? AND course_id=?'+lock_clause(DB_ENGINE),(unit_id,item['course_id'])).fetchone():
            raise HTTPException(404,'Learning unit not found in this course')
        prior=c.execute('SELECT id,progress_percent,completed_at FROM training_enrollment_unit_progress WHERE enrollment_id=? AND unit_id=?'+lock_clause(DB_ENGINE),(enrollment_id,unit_id)).fetchone()
        stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        done=(prior['completed_at'] if prior and prior['progress_percent']==100 and prior['completed_at'] else stamp) if body.progress_percent==100 else None
        if prior:
            c.execute('UPDATE training_enrollment_unit_progress SET progress_percent=?,completed_at=?,last_viewed_at=? WHERE id=?',(body.progress_percent,done,stamp,prior['id']))
        else:
            c.execute('INSERT INTO training_enrollment_unit_progress(enrollment_id,unit_id,progress_percent,completed_at,last_viewed_at) VALUES(?,?,?,?,?)',(enrollment_id,unit_id,body.progress_percent,done,stamp))
        if body.progress_percent>0 and item['status']=='Enrolled':
            c.execute("UPDATE enrollments SET status='In Progress' WHERE id=?",(enrollment_id,))
        audit(c,user['id'],'training.unit_progress.updated',f'{enrollment_id}:{unit_id}',str(body.progress_percent))
        return {'unit_id':unit_id,'progress_percent':body.progress_percent,'completed_at':done}
