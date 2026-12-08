"""Explicit, HR-admin-only CRUD for catalog extensions; no arbitrary SQL/table access."""
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import sqlite3
import json
from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from main import app, db, DB_ENGINE, require_hr, current_user, audit, rows
from leave_rules import lock_clause, write_lock

class Body(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
class Version(Body):
    version_label: str = Field(min_length=1,max_length=48)
    released_on: date | None = None
    lifecycle_state: Literal['planned','released','retired']
    release_notes: str = Field(default='',max_length=5000)
    @model_validator(mode='after')
    def valid(self):
        if self.lifecycle_state in ('released','retired') and not self.released_on: raise ValueError('Release date required')
        if self.lifecycle_state=='planned' and self.released_on: raise ValueError('Planned versions cannot have a release date')
        return self
class Milestone(Body):
    milestone_name: str = Field(min_length=1,max_length=160)
    due_date: date | None = None
    status: Literal['planned','active','complete','cancelled']
class Allocation(Body):
    employee_id: int = Field(gt=0)
    role_name: str = Field(min_length=1,max_length=80)
    starts_on: date
    ends_on: date | None = None
    allocation_percent: Decimal = Field(gt=0,le=100,max_digits=5,decimal_places=2)
    @model_validator(mode='after')
    def valid(self):
        if self.ends_on and self.ends_on<self.starts_on: raise ValueError('End date must follow start date')
        return self
class Warranty(Body):
    provider_name: str = Field(min_length=1,max_length=160)
    contract_reference: str = Field(min_length=1,max_length=100)
    start_date: date
    expiry_date: date
    @model_validator(mode='after')
    def valid(self):
        if self.expiry_date<self.start_date: raise ValueError('Expiry date must follow start date')
        return self

class CostCenter(Body):
    center_code: str = Field(min_length=1,max_length=48,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
    center_name: str = Field(min_length=1,max_length=160)
    active: bool = True
class WorkLocation(Body):
    location_code: str = Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
    location_name: str = Field(min_length=1,max_length=191)
    timezone_name: str = Field(min_length=1,max_length=80)
    is_active: bool = True
    @model_validator(mode='after')
    def valid(self):
        try: ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError,ValueError): raise ValueError('Select a valid IANA time zone')
        return self
class BusinessDay(Body):
    weekday_no: int = Field(ge=1,le=7)
    is_working_day: bool
    effective_from: date
class BillingCode(Body):
    billing_code: str = Field(min_length=1,max_length=64,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
    description: str = Field(min_length=1,max_length=255)
    billable: bool = True
    active: bool = True
class LearningUnit(Body):
    unit_no: int = Field(ge=1,le=65535)
    unit_title: str = Field(min_length=1,max_length=191)
    estimated_minutes: int | None = Field(default=None,ge=1,le=100000)
    required_flag: bool = True
class ReleaseCheck(Body):
    check_key: str = Field(min_length=1,max_length=80)
    check_status: Literal['pending','passed','failed']
    owner_id: int | None = Field(default=None,gt=0)
class Dependency(Body):
    predecessor_id: int = Field(gt=0)
    dependency_type: Literal['finish_to_start','start_to_start']
    lag_days: int = Field(ge=0,le=32767)

class Prerequisite(Body):
    prerequisite_id: int = Field(gt=0)
    mandatory: bool = True
class ShiftCoverage(Body):
    department_id: int = Field(gt=0)
    effective_date: date
    minimum_staff: int = Field(ge=0,le=65535)
    maximum_staff: int | None = Field(default=None,ge=0,le=65535)
    @model_validator(mode='after')
    def valid(self):
        if self.maximum_staff is not None and self.maximum_staff<self.minimum_staff: raise ValueError('Maximum must be at least the minimum')
        return self
class Orientation(Body):
    session_title: str = Field(min_length=1,max_length=160)
    starts_at: datetime
    attendance_status: Literal['scheduled','attended','missed','cancelled']
    @model_validator(mode='after')
    def valid(self):
        if self.starts_at.tzinfo is not None or self.starts_at.year<1000: raise ValueError('Enter a UTC date and time without an offset')
        return self
class Publication(Body):
    channel_code: str = Field(min_length=1,max_length=80,pattern=r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
    external_reference: str = Field(default='',max_length=191)
    publication_status: Literal['draft','published','withdrawn','failed']
    @model_validator(mode='after')
    def valid(self):
        if self.publication_status=='published' and not self.external_reference: raise ValueError('External posting reference required')
        return self
class Transfer(Body):
    recipient_id: int = Field(gt=0)
    topic: str = Field(min_length=1,max_length=191)
    due_date: date
    status: Literal['pending','submitted','accepted']
class Revocation(Body):
    owner_id: int | None = Field(default=None,gt=0)
    system_key: str = Field(min_length=1,max_length=100)
    due_at: datetime | None = None
    revocation_status: Literal['pending','completed','waived']
    @model_validator(mode='after')
    def valid(self):
        if self.due_at and (self.due_at.tzinfo is not None or self.due_at.year<1000): raise ValueError('Enter a UTC date and time without an offset')
        if self.revocation_status=='completed' and self.owner_id is None: raise ValueError('A responsible owner is required to record completion')
        return self


class PositionHistory(Body):
    position_title: str = Field(min_length=1,max_length=191)
    effective_from: date
    effective_to: date | None = None
    change_reason: str = Field(default='',max_length=255)
    @model_validator(mode='after')
    def valid(self):
        if self.effective_to and self.effective_to<self.effective_from: raise ValueError('End date must follow start date')
        return self
class SkillAssessment(Body):
    assessment_name: str = Field(min_length=1,max_length=160)
    assessed_at: datetime | None = None
    score: Decimal | None = Field(default=None,ge=0,le=100,max_digits=5,decimal_places=2)
    assessor_note: str = Field(default='',max_length=500)
    @model_validator(mode='after')
    def valid(self):
        if self.assessed_at and (self.assessed_at.tzinfo is not None or self.assessed_at.year<1000): raise ValueError('Enter UTC date and time without offset')
        if self.score is not None and not self.assessed_at: raise ValueError('Assessment date required for a score')
        return self
class Availability(Body):
    starts_at: datetime
    ends_at: datetime
    availability: Literal['available','unavailable','preferred']
    timezone_name: str = Field(min_length=1,max_length=80)
    @model_validator(mode='after')
    def valid(self):
        if any(x.tzinfo is not None or x.year<1000 for x in (self.starts_at,self.ends_at)): raise ValueError('Enter UTC date and time without offset')
        if self.ends_at<=self.starts_at: raise ValueError('End must follow start')
        try: ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError,ValueError): raise ValueError('Select a valid IANA time zone')
        return self
class Equipment(Body):
    asset_id: int | None = Field(default=None,gt=0)
    equipment_category: str = Field(min_length=1,max_length=100)
    needed_by: date | None = None
    request_status: Literal['requested','allocated','delivered','cancelled']
    @model_validator(mode='after')
    def valid(self):
        if self.request_status in ('allocated','delivered') and not self.asset_id: raise ValueError('Select an asset before allocation or delivery')
        return self
class LeaveHandover(Body):
    cover_employee_id: int = Field(gt=0)
    handover_title: str = Field(min_length=1,max_length=191)
    due_date: date | None = None
    completed: bool = False
class CheckinAgenda(Body):
    item_order: int = Field(ge=1,le=65535)
    topic: str = Field(min_length=1,max_length=191)
    item_status: Literal['planned','discussed','deferred']

class Certificate(Body):
    certificate_name: str = Field(min_length=1,max_length=191)
    issuer: str = Field(min_length=1,max_length=191)
    credential_reference: str = Field(default='',max_length=191)
    issued_on: date | None = None
    expires_on: date | None = None
    status: Literal['Active','Expired','Revoked']
    notes: str = Field(default='',max_length=1000)
    @model_validator(mode='after')
    def valid(self):
        if self.expires_on and self.issued_on and self.expires_on<self.issued_on: raise ValueError('Expiry cannot precede issue date')
        return self
class Education(Body):
    education_level: str = Field(min_length=1,max_length=100)
    qualification: str = Field(min_length=1,max_length=191)
    institution: str = Field(min_length=1,max_length=191)
    completion_year: int | None = Field(default=None,ge=1900,le=2100)
    verification_status: Literal['Unverified','Verified','Rejected']
class LicenseRenewal(Body):
    license_type: str = Field(min_length=1,max_length=100)
    renewal_due: date
    verification_status: Literal['Pending','Verified','Rejected']
    evidence_reference: str = Field(default='',max_length=191)
    @model_validator(mode='after')
    def valid(self):
        if self.verification_status=='Verified' and not self.evidence_reference: raise ValueError('Evidence reference required for verification')
        return self
class JobSkill(Body):
    skill_name: str = Field(min_length=1,max_length=120)
    minimum_years: Decimal = Field(ge=0,le=80,max_digits=5,decimal_places=2)
    is_required: bool = True
    requirement_status: Literal['Active','Inactive']
class RatingScale(Body):
    rating_value: int = Field(ge=1,le=5)
    rating_label: str = Field(min_length=1,max_length=80)
    description: str = Field(default='',max_length=255)
class AppraisalCriterion(Body):
    criterion_key: str = Field(min_length=1,max_length=80)
    score: Decimal = Field(ge=0,max_digits=8,decimal_places=3)
    maximum_score: Decimal = Field(gt=0,max_digits=8,decimal_places=3)
    weight: Decimal = Field(gt=0,le=1,max_digits=7,decimal_places=6)
    @model_validator(mode='after')
    def valid(self):
        if self.score>self.maximum_score: raise ValueError('Score cannot exceed maximum')
        return self

class TaskDependency(Body):
    depends_on_id: int = Field(gt=0)
    relationship: Literal['finish_to_start','start_to_start']
class GoalDependency(Body):
    depends_on_id: int = Field(gt=0)
    relationship: Literal['blocks','supports']
class SLAPause(Body):
    paused_at: datetime
    resumed_at: datetime | None = None
    pause_reason: str = Field(min_length=1,max_length=255)
    @model_validator(mode='after')
    def valid(self):
        for value in (self.paused_at,self.resumed_at):
            if value and (value.tzinfo is not None or value.year<1000): raise ValueError('Use UTC date and time without offset')
        if self.resumed_at and self.resumed_at<=self.paused_at: raise ValueError('Resume must follow pause')
        return self

class VoiceMilestone(Body):
    milestone: str = Field(min_length=1,max_length=160)
    due_at: datetime | None = None
    outcome: str = Field(default='',max_length=500)
    completed: bool = False
    @model_validator(mode='after')
    def valid(self):
        if self.due_at and (self.due_at.tzinfo is not None or self.due_at.year<1000): raise ValueError('Use UTC without offset')
        if self.completed and not self.outcome: raise ValueError('Outcome is required for completion')
        return self
class DevelopmentEvidence(Body):
    evidence_reference: str = Field(min_length=1,max_length=191)
    review_status: Literal['pending','accepted','rejected']
class AssetReservation(Body):
    employee_id: int = Field(gt=0)
    starts_at: datetime
    ends_at: datetime
    reservation_status: Literal['pending','approved','rejected','cancelled']
    @model_validator(mode='after')
    def valid(self):
        if any(x.tzinfo is not None or x.year<1000 or x.microsecond for x in (self.starts_at,self.ends_at)): raise ValueError('Use UTC without offset, to whole seconds')
        if self.ends_at<=self.starts_at: raise ValueError('End must follow start')
        return self

class InterviewProposal(Body):
    proposed_start: datetime
    duration_minutes: int = Field(ge=15,le=180)
    timezone_name: str = Field(min_length=1,max_length=80)
    proposal_status: Literal['pending','declined','expired']
    @model_validator(mode='after')
    def valid(self):
        if self.proposed_start.tzinfo is not None or self.proposed_start.year<1000 or self.proposed_start.microsecond: raise ValueError('Enter UTC date and time to whole seconds without offset')
        try: ZoneInfo(self.timezone_name)
        except (ZoneInfoNotFoundError,ValueError): raise ValueError('Choose a valid IANA time zone')
        return self
class ExpenseLine(Body):
    line_number: int = Field(ge=1,le=100000)
    description: str = Field(min_length=1,max_length=255)
    amount: Decimal = Field(gt=0,max_digits=18,decimal_places=2)
    expense_date: date
class BenefitRule(Body):
    rule_name: str = Field(min_length=1,max_length=160)
    criteria_text: str = Field(min_length=1,max_length=2000)
    effective_from: date
    effective_to: date | None = None
    @model_validator(mode='after')
    def valid(self):
        if self.effective_to and self.effective_to<self.effective_from: raise ValueError('End date must follow start date')
        return self

Kind = Literal['interview-proposals','expense-lines','benefit-rules','voice-milestones','development-evidence','asset-reservations','task-dependencies','goal-dependencies','sla-pauses','certificates','education-records','license-renewals','job-skills','rating-scales','appraisal-criteria','position-history','skill-assessments','shift-availability','onboarding-equipment','leave-handovers','checkin-agenda','versions','milestones','allocations','warranties','cost-centers','work-locations','business-days','billing-codes','learning-units','release-checks','milestone-dependencies','prerequisites','shift-coverage','orientation','job-channels','knowledge-transfer','access-revocation']
# Only fixed, reviewed SQL identifiers. Parent ID and record ID always bound.
SPECS = {
 'interview-proposals': ('interview_reschedule_proposals','interview_id','interviews',InterviewProposal,('proposed_start','duration_minutes','timezone_name','proposal_status','proposed_by')),
 'expense-lines': ('expense_claim_line_items','expense_id','expenses',ExpenseLine,('line_number','description','amount','currency','expense_date')),
 'benefit-rules': ('benefit_plan_eligibility_rules','plan_id','benefit_plans',BenefitRule,('rule_name','criteria_json','effective_from','effective_to')),
 'voice-milestones': ('employee_voice_resolution_milestones','case_id','employee_voice_cases',VoiceMilestone,('milestone','due_at','outcome','completed_at')),
 'development-evidence': ('development_milestone_completion_evidence','milestone_id','performance_development_milestones',DevelopmentEvidence,('evidence_reference','review_status','submitted_at')),
 'asset-reservations': ('asset_reservation_requests','asset_id','assets',AssetReservation,('employee_id','starts_at','ends_at','reservation_status')),
 'task-dependencies': ('hr_task_dependency_links','task_id','hr_tasks',TaskDependency,('depends_on_id','relationship')),
 'goal-dependencies': ('goal_dependency_links','goal_id','goals',GoalDependency,('depends_on_id','relationship')),
 'sla-pauses': ('service_request_sla_pauses','request_id','service_requests',SLAPause,('paused_at','resumed_at','pause_reason')),
 'certificates': ('employee_certifications','employee_id','employees',Certificate,('certificate_name', 'issuer', 'credential_reference', 'issued_on', 'expires_on', 'status', 'notes')),
 'education-records': ('employee_education_records','employee_id','employees',Education,('education_level', 'qualification', 'institution', 'completion_year', 'verification_status')),
 'license-renewals': ('employee_license_renewals','employee_id','employees',LicenseRenewal,('license_type', 'renewal_due', 'verification_status', 'evidence_reference')),
 'job-skills': ('recruitment_job_skill_requirements','job_id','jobs',JobSkill,('skill_name', 'minimum_years', 'is_required', 'requirement_status')),
 'rating-scales': ('performance_cycle_rating_scales','cycle_id','performance_review_cycles',RatingScale,('rating_value', 'rating_label', 'description')),
 'appraisal-criteria': ('performance_appraisal_rating_breakdown','appraisal_id','performance_appraisals',AppraisalCriterion,('criterion_key', 'score', 'maximum_score', 'weight')),

 'checkin-agenda': ('performance_checkin_agenda_items', 'checkin_id', 'performance_checkins', CheckinAgenda, ('item_order', 'topic', 'item_status')),
 'leave-handovers': ('leave_request_handover_items', 'leave_request_id', 'leave_requests', LeaveHandover, ('cover_employee_id', 'handover_title', 'due_date', 'completed_at')),
 'onboarding-equipment': ('onboarding_equipment_requests', 'onboarding_id', 'onboarding', Equipment, ('asset_id', 'equipment_category', 'needed_by', 'request_status')),
 'shift-availability': ('shift_employee_availability_windows', 'employee_id', 'employees', Availability, ('starts_at', 'ends_at', 'availability', 'timezone_name')),
 'skill-assessments': ('skill_assessment_sessions', 'employee_id', 'employees', SkillAssessment, ('assessment_name', 'assessed_at', 'score', 'assessor_note')),
 'position-history': ('employee_position_history', 'employee_id', 'employees', PositionHistory, ('position_title', 'effective_from', 'effective_to', 'change_reason')),
 'versions': ('product_catalog_versions','catalog_id','products',Version,('version_label','released_on','lifecycle_state','release_notes')),
 'milestones': ('project_catalog_milestones','catalog_id','projects',Milestone,('milestone_name','due_date','status')),
 'allocations': ('project_catalog_team_allocations','catalog_id','projects',Allocation,('employee_id','role_name','starts_on','ends_on','allocation_percent')),
 'warranties': ('asset_warranty_contracts','asset_id','assets',Warranty,('provider_name','contract_reference','start_date','expiry_date')),
 'cost-centers': ('organization_cost_centers','department_id','departments',CostCenter,('center_code','center_name','active')),
 'work-locations': ('organization_work_locations','office_id','offices',WorkLocation,('location_code','location_name','timezone_name','is_active')),
 'business-days': ('organization_business_calendar_rules','office_id','offices',BusinessDay,('weekday_no','is_working_day','effective_from')),
 'billing-codes': ('project_timesheet_billing_codes','catalog_id','projects',BillingCode,('billing_code','description','billable','active')),
 'learning-units': ('training_course_learning_units','course_id','courses',LearningUnit,('unit_no','unit_title','estimated_minutes','required_flag')),
 'release-checks': ('product_version_release_checklists','version_id','versions',ReleaseCheck,('check_key','check_status','owner_id')),
 'milestone-dependencies': ('project_milestone_dependency_links','milestone_id','milestones',Dependency,('predecessor_id','dependency_type','lag_days')),
 'prerequisites': ('training_course_prerequisites','course_id','courses',Prerequisite,('prerequisite_id', 'mandatory')),
 'shift-coverage': ('shift_coverage_requirements','shift_id','shifts',ShiftCoverage,('department_id', 'effective_date', 'minimum_staff', 'maximum_staff')),
 'orientation': ('onboarding_orientation_sessions','onboarding_id','onboarding',Orientation,('session_title', 'starts_at', 'attendance_status')),
 'job-channels': ('recruitment_job_publication_channels','job_id','jobs',Publication,('channel_code', 'external_reference', 'publication_status')),
 'knowledge-transfer': ('offboarding_knowledge_transfer_items','offboarding_id','offboarding',Transfer,('recipient_id', 'topic', 'due_date', 'status')),
 'access-revocation': ('offboarding_access_revocation_tasks','offboarding_id','offboarding',Revocation,('owner_id', 'system_key', 'due_at', 'revocation_status')),
}
# Explicit SQL references also make these workflows discoverable by the source audit.
READ = {
 'interview-proposals': 'SELECT id,interview_id,proposed_by,proposed_start,duration_minutes,timezone_name,proposal_status,created_at FROM interview_reschedule_proposals',
 'expense-lines': 'SELECT id,expense_id,line_number,description,amount,currency,expense_date,created_at FROM expense_claim_line_items',
 'benefit-rules': 'SELECT id,plan_id,rule_name,criteria_json,effective_from,effective_to,created_at FROM benefit_plan_eligibility_rules',
 'voice-milestones': 'SELECT id,case_id,milestone,due_at,outcome,completed_at,created_at FROM employee_voice_resolution_milestones',
 'development-evidence': 'SELECT id,milestone_id,evidence_reference,review_status,submitted_at,created_at FROM development_milestone_completion_evidence',
 'asset-reservations': 'SELECT id,asset_id,employee_id,starts_at,ends_at,reservation_status,created_at FROM asset_reservation_requests',
 'task-dependencies': 'SELECT id,task_id,depends_on_id,relationship,created_at FROM hr_task_dependency_links',
 'goal-dependencies': 'SELECT id,goal_id,depends_on_id,relationship,created_at FROM goal_dependency_links',
 'sla-pauses': 'SELECT id,request_id,paused_at,resumed_at,pause_reason,created_at FROM service_request_sla_pauses',
 'certificates': "SELECT id,employee_id,certificate_name,issuer,credential_reference,issued_on,expires_on,status,notes,created_by,created_at,updated_at FROM employee_certifications",
 'education-records': "SELECT id,employee_id,education_level,qualification,institution,completion_year,verification_status,verified_by,verified_at,recorded_at FROM employee_education_records",
 'license-renewals': "SELECT id,employee_id,license_type,renewal_due,verification_status,evidence_reference,reviewer_id,reviewed_at,created_at FROM employee_license_renewals",
 'job-skills': "SELECT id,job_id,skill_name,minimum_years,is_required,requirement_status,updated_by,updated_at FROM recruitment_job_skill_requirements",
 'rating-scales': "SELECT id,cycle_id,rating_value,rating_label,description,created_at FROM performance_cycle_rating_scales",
 'appraisal-criteria': "SELECT id,appraisal_id,criterion_key,score,maximum_score,weight,created_at FROM performance_appraisal_rating_breakdown",

 'checkin-agenda': 'SELECT id,checkin_id,item_order,topic,item_status,created_at FROM performance_checkin_agenda_items',
 'leave-handovers': 'SELECT id,leave_request_id,cover_employee_id,handover_title,due_date,completed_at,created_at FROM leave_request_handover_items',
 'onboarding-equipment': 'SELECT id,onboarding_id,asset_id,equipment_category,needed_by,request_status,created_at FROM onboarding_equipment_requests',
 'shift-availability': 'SELECT id,employee_id,starts_at,ends_at,availability,timezone_name,created_at FROM shift_employee_availability_windows',
 'skill-assessments': 'SELECT id,employee_id,assessment_name,assessed_at,score,assessor_note,created_at FROM skill_assessment_sessions',
 'position-history': 'SELECT id,employee_id,position_title,effective_from,effective_to,change_reason,created_at FROM employee_position_history',
 'versions': 'SELECT id,catalog_id,version_label,released_on,lifecycle_state,release_notes,created_at FROM product_catalog_versions',
 'milestones': 'SELECT id,catalog_id,milestone_name,due_date,status,completed_at,created_at FROM project_catalog_milestones',
 'allocations': 'SELECT id,catalog_id,employee_id,role_name,starts_on,ends_on,allocation_percent,created_at FROM project_catalog_team_allocations',
 'warranties': 'SELECT id,asset_id,provider_name,contract_reference,start_date,expiry_date,created_at FROM asset_warranty_contracts',
 'cost-centers': 'SELECT id,department_id,center_code,center_name,active,created_at FROM organization_cost_centers',
 'work-locations': 'SELECT id,office_id,location_code,location_name,timezone_name,is_active,created_at FROM organization_work_locations',
 'business-days': 'SELECT id,office_id,weekday_no,is_working_day,effective_from,created_at FROM organization_business_calendar_rules',
 'billing-codes': 'SELECT id,catalog_id,billing_code,description,billable,active,created_at FROM project_timesheet_billing_codes',
 'learning-units': 'SELECT id,course_id,unit_no,unit_title,estimated_minutes,required_flag,created_at FROM training_course_learning_units',
 'release-checks': 'SELECT id,version_id,check_key,check_status,owner_id,checked_at,created_at FROM product_version_release_checklists',
 'milestone-dependencies': 'SELECT id,milestone_id,predecessor_id,dependency_type,lag_days,created_at FROM project_milestone_dependency_links',
 'prerequisites': 'SELECT id,course_id,prerequisite_id,mandatory,created_at FROM training_course_prerequisites',
 'shift-coverage': 'SELECT id,shift_id,department_id,effective_date,minimum_staff,maximum_staff,created_at FROM shift_coverage_requirements',
 'orientation': 'SELECT id,onboarding_id,session_title,starts_at,attendance_status,completed_at,created_at FROM onboarding_orientation_sessions',
 'job-channels': 'SELECT id,job_id,channel_code,external_reference,publication_status,published_at,created_at FROM recruitment_job_publication_channels',
 'knowledge-transfer': 'SELECT id,offboarding_id,recipient_id,topic,due_date,status,accepted_at,created_at FROM offboarding_knowledge_transfer_items',
 'access-revocation': 'SELECT id,offboarding_id,owner_id,system_key,due_at,revocation_status,completed_at,created_at FROM offboarding_access_revocation_tasks',
}

@app.on_event('startup')
def init_feature_records():
    if DB_ENGINE=='mysql': return
    # Isolated test fixtures only, matching the production table contracts.
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS interview_reschedule_proposals (id INTEGER PRIMARY KEY,interview_id INTEGER REFERENCES interviews(id) ON DELETE SET NULL,proposed_by INTEGER REFERENCES employees(id) ON DELETE SET NULL,proposed_start TEXT NOT NULL,duration_minutes INTEGER NOT NULL,timezone_name TEXT NOT NULL,proposal_status TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS expense_claim_line_items (id INTEGER PRIMARY KEY,expense_id INTEGER NOT NULL REFERENCES expenses(id),line_number INTEGER NOT NULL,description TEXT NOT NULL,amount NUMERIC NOT NULL CHECK(amount>=0),currency TEXT NOT NULL,expense_date TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(expense_id,line_number));
CREATE TABLE IF NOT EXISTS benefit_plan_eligibility_rules (id INTEGER PRIMARY KEY,plan_id INTEGER NOT NULL REFERENCES benefit_plans(id),rule_name TEXT NOT NULL COLLATE NOCASE,criteria_json TEXT NOT NULL,effective_from TEXT NOT NULL,effective_to TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(plan_id,rule_name,effective_from));

CREATE TABLE IF NOT EXISTS employee_voice_resolution_milestones (id INTEGER PRIMARY KEY,case_id INTEGER NOT NULL REFERENCES employee_voice_cases(id),milestone TEXT NOT NULL,due_at TEXT,completed_at TEXT,outcome TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS development_milestone_completion_evidence (id INTEGER PRIMARY KEY,milestone_id INTEGER REFERENCES performance_development_milestones(id) ON DELETE SET NULL,evidence_reference TEXT NOT NULL,review_status TEXT NOT NULL DEFAULT 'pending',submitted_at TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS asset_reservation_requests (id INTEGER PRIMARY KEY,asset_id INTEGER REFERENCES assets(id) ON DELETE SET NULL,employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,starts_at TEXT NOT NULL,ends_at TEXT NOT NULL,reservation_status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS hr_task_dependency_links (id INTEGER PRIMARY KEY, task_id INTEGER NOT NULL REFERENCES hr_tasks(id), depends_on_id INTEGER NOT NULL REFERENCES hr_tasks(id), relationship TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(task_id,depends_on_id), CHECK(task_id<>depends_on_id));
CREATE TABLE IF NOT EXISTS goal_dependency_links (id INTEGER PRIMARY KEY, goal_id INTEGER NOT NULL REFERENCES goals(id), depends_on_id INTEGER NOT NULL REFERENCES goals(id), relationship TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(goal_id,depends_on_id), CHECK(goal_id<>depends_on_id));
CREATE TABLE IF NOT EXISTS service_request_sla_pauses (id INTEGER PRIMARY KEY, request_id INTEGER NOT NULL REFERENCES service_requests(id), paused_at TEXT NOT NULL, resumed_at TEXT, pause_reason TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, CHECK(resumed_at IS NULL OR resumed_at>=paused_at));
CREATE TABLE IF NOT EXISTS employee_certifications (id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id), certificate_name TEXT NOT NULL, issuer TEXT NOT NULL, credential_reference TEXT, issued_on TEXT, expires_on TEXT, status TEXT NOT NULL, notes TEXT NOT NULL DEFAULT '', created_by INTEGER REFERENCES employees(id), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS employee_education_records (id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id), education_level TEXT NOT NULL, qualification TEXT NOT NULL, institution TEXT NOT NULL, completion_year INTEGER, verification_status TEXT NOT NULL, verified_by INTEGER REFERENCES employees(id), verified_at TEXT, recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS employee_license_renewals (id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id), license_type TEXT NOT NULL, renewal_due TEXT NOT NULL, verification_status TEXT NOT NULL, evidence_reference TEXT, reviewer_id INTEGER REFERENCES employees(id), reviewed_at TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS recruitment_job_skill_requirements (id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id), skill_name TEXT NOT NULL COLLATE NOCASE, minimum_years NUMERIC NOT NULL CHECK(minimum_years>=0), is_required INTEGER NOT NULL, requirement_status TEXT NOT NULL, updated_by INTEGER NOT NULL REFERENCES employees(id), updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(job_id,skill_name));
CREATE TABLE IF NOT EXISTS performance_cycle_rating_scales (id INTEGER PRIMARY KEY, cycle_id INTEGER NOT NULL REFERENCES performance_review_cycles(id), rating_value INTEGER NOT NULL, rating_label TEXT NOT NULL, description TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(cycle_id,rating_value));
CREATE TABLE IF NOT EXISTS performance_appraisal_rating_breakdown (id INTEGER PRIMARY KEY, appraisal_id INTEGER REFERENCES performance_appraisals(id) ON DELETE SET NULL, criterion_key TEXT NOT NULL COLLATE NOCASE, score NUMERIC NOT NULL, maximum_score NUMERIC NOT NULL CHECK(maximum_score>0), weight NUMERIC NOT NULL CHECK(weight BETWEEN 0 AND 1), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(appraisal_id,criterion_key));
CREATE TABLE IF NOT EXISTS service_request_satisfaction_ratings (id INTEGER PRIMARY KEY, request_id INTEGER REFERENCES service_requests(id) ON DELETE SET NULL, employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), comment_text TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(request_id,employee_id));
CREATE TABLE IF NOT EXISTS performance_checkin_agenda_items (id INTEGER PRIMARY KEY, checkin_id INTEGER REFERENCES performance_checkins(id) ON DELETE SET NULL, item_order INTEGER NOT NULL, topic TEXT NOT NULL, item_status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(checkin_id,item_order));
CREATE TABLE IF NOT EXISTS leave_request_handover_items (id INTEGER PRIMARY KEY, leave_request_id INTEGER REFERENCES leave_requests(id) ON DELETE SET NULL, cover_employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, handover_title TEXT NOT NULL, due_date TEXT, completed_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS onboarding_equipment_requests (id INTEGER PRIMARY KEY, onboarding_id INTEGER REFERENCES onboarding(id) ON DELETE SET NULL, asset_id INTEGER REFERENCES assets(id) ON DELETE SET NULL, equipment_category TEXT NOT NULL, needed_by TEXT, request_status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS shift_employee_availability_windows (id INTEGER PRIMARY KEY, employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, availability TEXT NOT NULL, timezone_name TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(employee_id,starts_at,ends_at));
CREATE TABLE IF NOT EXISTS skill_assessment_sessions (id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id), assessment_name TEXT NOT NULL, assessed_at TEXT, score NUMERIC CHECK(score BETWEEN 0 AND 100), assessor_note TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS employee_position_history (id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id), position_title TEXT NOT NULL, effective_from TEXT NOT NULL, effective_to TEXT, change_reason TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(employee_id,effective_from));
CREATE TABLE IF NOT EXISTS product_catalog_versions (id INTEGER PRIMARY KEY, catalog_id INTEGER NOT NULL REFERENCES hrm_work_catalog(id), version_label TEXT NOT NULL, released_on TEXT, lifecycle_state TEXT NOT NULL CHECK(lifecycle_state IN ('planned','released','retired')), release_notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(catalog_id,version_label COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS project_catalog_milestones (id INTEGER PRIMARY KEY, catalog_id INTEGER NOT NULL REFERENCES hrm_work_catalog(id), milestone_name TEXT NOT NULL, due_date TEXT, completed_at TEXT, status TEXT NOT NULL CHECK(status IN ('planned','active','complete','cancelled')), created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS project_catalog_team_allocations (id INTEGER PRIMARY KEY, catalog_id INTEGER NOT NULL REFERENCES hrm_work_catalog(id), employee_id INTEGER NOT NULL REFERENCES employees(id), role_name TEXT NOT NULL, starts_on TEXT NOT NULL, ends_on TEXT, allocation_percent NUMERIC NOT NULL CHECK(allocation_percent BETWEEN 0 AND 100), created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(catalog_id,employee_id,starts_on));
CREATE TABLE IF NOT EXISTS asset_warranty_contracts (id INTEGER PRIMARY KEY, asset_id INTEGER NOT NULL REFERENCES assets(id), provider_name TEXT NOT NULL, contract_reference TEXT NOT NULL, start_date TEXT NOT NULL, expiry_date TEXT NOT NULL CHECK(expiry_date>=start_date), created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(asset_id,contract_reference COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS product_version_release_checklists (id INTEGER PRIMARY KEY, version_id INTEGER REFERENCES product_catalog_versions(id) ON DELETE SET NULL, owner_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, check_key TEXT NOT NULL, check_status TEXT DEFAULT 'pending', checked_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(version_id,check_key COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS project_milestone_dependency_links (id INTEGER PRIMARY KEY, milestone_id INTEGER REFERENCES project_catalog_milestones(id) ON DELETE SET NULL, predecessor_id INTEGER REFERENCES project_catalog_milestones(id) ON DELETE SET NULL, dependency_type TEXT DEFAULT 'finish_to_start', lag_days INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(milestone_id,predecessor_id));
CREATE TABLE IF NOT EXISTS organization_cost_centers (id INTEGER PRIMARY KEY, department_id INTEGER NOT NULL REFERENCES departments(id), center_code TEXT NOT NULL UNIQUE COLLATE NOCASE, center_name TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS organization_work_locations (id INTEGER PRIMARY KEY, office_id INTEGER REFERENCES organization_offices(id) ON DELETE SET NULL, location_code TEXT NOT NULL, location_name TEXT NOT NULL, timezone_name TEXT NOT NULL, is_active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(office_id,location_code COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS organization_business_calendar_rules (id INTEGER PRIMARY KEY, office_id INTEGER REFERENCES organization_offices(id) ON DELETE SET NULL, weekday_no INTEGER NOT NULL CHECK(weekday_no BETWEEN 1 AND 7), is_working_day INTEGER NOT NULL, effective_from TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(office_id,weekday_no,effective_from));
CREATE TABLE IF NOT EXISTS project_timesheet_billing_codes (id INTEGER PRIMARY KEY, catalog_id INTEGER NOT NULL REFERENCES hrm_work_catalog(id), billing_code TEXT NOT NULL, description TEXT NOT NULL, billable INTEGER NOT NULL DEFAULT 1, active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(catalog_id,billing_code COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS training_course_learning_units (id INTEGER PRIMARY KEY, course_id INTEGER REFERENCES courses(id) ON DELETE SET NULL, unit_no INTEGER NOT NULL, unit_title TEXT NOT NULL, estimated_minutes INTEGER, required_flag INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(course_id,unit_no));
CREATE TABLE IF NOT EXISTS training_enrollment_unit_progress (id INTEGER PRIMARY KEY, enrollment_id INTEGER REFERENCES enrollments(id) ON DELETE SET NULL, unit_id INTEGER REFERENCES training_course_learning_units(id) ON DELETE SET NULL, progress_percent INTEGER NOT NULL DEFAULT 0, completed_at TEXT, last_viewed_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(enrollment_id,unit_id));
CREATE TABLE IF NOT EXISTS training_course_prerequisites (id INTEGER PRIMARY KEY, course_id INTEGER NOT NULL REFERENCES courses(id), prerequisite_id INTEGER NOT NULL REFERENCES courses(id), mandatory INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(course_id,prerequisite_id), CHECK(course_id<>prerequisite_id));
CREATE TABLE IF NOT EXISTS shift_coverage_requirements (id INTEGER PRIMARY KEY, shift_id INTEGER NOT NULL REFERENCES shifts(id), department_id INTEGER NOT NULL REFERENCES departments(id), effective_date TEXT NOT NULL, minimum_staff INTEGER NOT NULL, maximum_staff INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(shift_id,department_id,effective_date), CHECK(maximum_staff IS NULL OR maximum_staff>=minimum_staff));
CREATE TABLE IF NOT EXISTS onboarding_orientation_sessions (id INTEGER PRIMARY KEY, onboarding_id INTEGER NOT NULL REFERENCES onboarding(id), session_title TEXT NOT NULL, starts_at TEXT NOT NULL, completed_at TEXT, attendance_status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS recruitment_job_publication_channels (id INTEGER PRIMARY KEY, job_id INTEGER REFERENCES jobs(id) ON DELETE SET NULL, channel_code TEXT NOT NULL, external_reference TEXT, publication_status TEXT NOT NULL DEFAULT 'draft', published_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(job_id,channel_code COLLATE NOCASE));
CREATE TABLE IF NOT EXISTS offboarding_knowledge_transfer_items (id INTEGER PRIMARY KEY, offboarding_id INTEGER NOT NULL REFERENCES offboarding(id), recipient_id INTEGER NOT NULL REFERENCES employees(id), topic TEXT NOT NULL, due_date TEXT NOT NULL, accepted_at TEXT, status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL);
CREATE TABLE IF NOT EXISTS offboarding_access_revocation_tasks (id INTEGER PRIMARY KEY, offboarding_id INTEGER REFERENCES offboarding(id) ON DELETE SET NULL, owner_id INTEGER REFERENCES employees(id) ON DELETE SET NULL, system_key TEXT NOT NULL, due_at TEXT, revocation_status TEXT NOT NULL DEFAULT 'pending', completed_at TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL, UNIQUE(offboarding_id,system_key COLLATE NOCASE));
''')

def parent(c,kind,pid,lock=False):
    spec=SPECS[kind]; suffix=lock_clause(DB_ENGINE) if lock else ''
    ptype=spec[2]
    if ptype in ('versions','milestones'):
        # Lock the catalog first so nested records and existing catalog CRUD serialize.
        table='product_catalog_versions' if ptype=='versions' else 'project_catalog_milestones'
        catalog_kind='products' if ptype=='versions' else 'projects'
        sub=c.execute(f'SELECT catalog_id FROM {table} WHERE id=?',(pid,)).fetchone()
        if not sub: raise HTTPException(404,'Parent record not found')
        parent(c,'versions' if ptype=='versions' else 'milestones',sub['catalog_id'],lock)
        row=c.execute(f'SELECT * FROM {table} WHERE id=? AND catalog_id=?'+suffix,(pid,sub['catalog_id'])).fetchone()
    elif ptype=='assets':
        row=c.execute('SELECT id FROM assets WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='departments':
        row=c.execute('SELECT id FROM departments WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='offices':
        row=c.execute('SELECT id,is_active FROM organization_offices WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype in ('interviews','expenses','benefit_plans','shifts','jobs','onboarding','offboarding','employees','leave_requests','performance_checkins','performance_review_cycles','performance_appraisals','hr_tasks','goals','service_requests','employee_voice_cases','performance_development_milestones'):
        row=c.execute(f'SELECT * FROM {ptype} WHERE id=?'+suffix,(pid,)).fetchone()
    elif ptype=='courses':
        row=c.execute('SELECT id FROM courses WHERE id=?'+suffix,(pid,)).fetchone()
    else:
        row=c.execute('SELECT id FROM hrm_work_catalog WHERE kind=? AND id=? AND archived_at IS NULL'+suffix,(ptype,pid)).fetchone()
    if not row: raise HTTPException(404,'Active parent record not found')
    return dict(row)

def public_record(kind, record):
    if kind=='benefit-rules':
        raw=record.pop('criteria_json')
        parsed=json.loads(raw) if isinstance(raw,str) else raw
        record['criteria_text']=parsed.get('manual_criteria','') if isinstance(parsed,dict) else ''
        record['legacy_criteria']=not (isinstance(parsed,dict) and set(parsed)=={'manual_criteria'} and isinstance(parsed['manual_criteria'],str))
    return record

def find(c,kind,pid,rid,lock=False):
    row=c.execute(READ[kind]+f' WHERE {SPECS[kind][1]}=? AND id=?'+(lock_clause(DB_ENGINE) if lock else ''),(pid,rid)).fetchone()
    if not row: raise HTTPException(404,'Record not found under this parent')
    return public_record(kind,dict(row))

@app.get('/api/feature-records/{kind}/parents')
def list_parents(kind:Kind,user=Depends(require_hr)):
    with db() as c:
        if kind=='interview-proposals': return rows(c.execute('SELECT i.id,ca.name AS name,i.scheduled_at AS code FROM interviews i JOIN candidates ca ON ca.id=i.candidate_id ORDER BY i.id DESC'))
        if kind=='expense-lines': return rows(c.execute('SELECT x.id,x.title AS name,e.code FROM expenses x JOIN employees e ON e.id=x.employee_id WHERE x.employee_id<>? ORDER BY x.id DESC',(user['id'],)))
        if kind=='benefit-rules': return rows(c.execute('SELECT id,name,category AS code FROM benefit_plans ORDER BY name,id'))
        if kind=='voice-milestones': return rows(c.execute('SELECT id,title AS name,status AS code FROM employee_voice_cases WHERE reporter_id<>? ORDER BY id DESC',(user['id'],)))
        if kind=='development-evidence': return rows(c.execute('SELECT m.id,m.title AS name,p.title AS code FROM performance_development_milestones m JOIN performance_development_plans p ON p.id=m.plan_id ORDER BY m.id DESC'))
        if kind=='asset-reservations': return rows(c.execute('SELECT id,asset_name AS name,serial_number AS code FROM assets ORDER BY asset_name,id'))
        if kind=='task-dependencies': return rows(c.execute('SELECT t.id,t.title AS name,e.code FROM hr_tasks t JOIN employees e ON e.id=t.assignee_id ORDER BY t.id DESC'))
        if kind=='goal-dependencies': return rows(c.execute('SELECT g.id,g.title AS name,e.code FROM goals g JOIN employees e ON e.id=g.employee_id ORDER BY g.id DESC'))
        if kind=='sla-pauses': return rows(c.execute('SELECT r.id,r.subject AS name,r.status AS code FROM service_requests r ORDER BY r.id DESC'))
        if kind in ('certificates','education-records','license-renewals','position-history','skill-assessments','shift-availability'): return rows(c.execute('SELECT id,name,code FROM employees WHERE account_deleted_at IS NULL ORDER BY name,id'))
        if kind=='onboarding-equipment': return rows(c.execute('SELECT o.id,o.title AS name,e.code FROM onboarding o JOIN employees e ON e.id=o.employee_id ORDER BY o.id DESC'))
        if kind=='leave-handovers': return rows(c.execute("SELECT l.id,e.name AS name,l.start_date AS code FROM leave_requests l JOIN employees e ON e.id=l.employee_id WHERE l.status='Approved' ORDER BY l.id DESC"))
        if kind=='checkin-agenda': return rows(c.execute('SELECT ch.id,e.name AS name,ch.meeting_on AS code FROM performance_checkins ch JOIN employees e ON e.id=ch.employee_id ORDER BY ch.id DESC'))
        if kind=='warranties': return rows(c.execute('SELECT id,asset_name AS name,serial_number AS code FROM assets ORDER BY asset_name,id'))
        if kind=='cost-centers': return rows(c.execute('SELECT id,name,name AS code FROM departments ORDER BY name,id'))
        if kind in ('work-locations','business-days'): return rows(c.execute('SELECT id,name,code FROM organization_offices ORDER BY name,id'))
        if kind in ('learning-units','prerequisites'): return rows(c.execute('SELECT id,title AS name,category AS code FROM courses ORDER BY title,id'))
        if kind=='shift-coverage': return rows(c.execute('SELECT id,name,location AS code FROM shifts ORDER BY name,id'))
        if kind=='rating-scales': return rows(c.execute('SELECT id,name,status AS code FROM performance_review_cycles ORDER BY id DESC'))
        if kind=='appraisal-criteria': return rows(c.execute('SELECT a.id,e.name,cy.name AS code FROM performance_appraisals a JOIN employees e ON e.id=a.employee_id JOIN performance_review_cycles cy ON cy.id=a.cycle_id ORDER BY a.id DESC'))
        if kind in ('job-skills','job-channels'): return rows(c.execute('SELECT id,title AS name,department AS code FROM jobs ORDER BY title,id'))
        if kind=='orientation': return rows(c.execute('SELECT o.id,o.title AS name,e.code FROM onboarding o JOIN employees e ON e.id=o.employee_id ORDER BY o.id DESC'))
        if kind in ('knowledge-transfer','access-revocation'): return rows(c.execute('SELECT o.id,e.name AS name,e.code FROM offboarding o JOIN employees e ON e.id=o.employee_id ORDER BY o.id DESC'))
        if kind=='release-checks': return rows(c.execute('''SELECT v.id,v.version_label AS name,c.code FROM product_catalog_versions v JOIN hrm_work_catalog c ON c.id=v.catalog_id WHERE c.kind='products' AND c.archived_at IS NULL ORDER BY c.code,v.version_label,v.id'''))
        if kind=='milestone-dependencies': return rows(c.execute('''SELECT m.id,m.milestone_name AS name,c.code FROM project_catalog_milestones m JOIN hrm_work_catalog c ON c.id=m.catalog_id WHERE c.kind='projects' AND c.archived_at IS NULL ORDER BY c.code,m.milestone_name,m.id'''))
        return rows(c.execute('SELECT id,name,code FROM hrm_work_catalog WHERE kind=? AND archived_at IS NULL ORDER BY name,id',(SPECS[kind][2],)))

@app.get('/api/feature-records/{kind}/{parent_id}')
def list_records(kind:Kind,parent_id:int,user=Depends(require_hr),limit:int=Query(200,ge=1,le=500),offset:int=Query(0,ge=0)):
    with db() as c:
        pr=parent(c,kind,parent_id)
        if kind=='voice-milestones' and pr['reporter_id']==user['id']: raise HTTPException(403,'Cannot manage your own concern')
        if kind=='expense-lines' and pr['employee_id']==user['id']: raise HTTPException(403,'Cannot manage your own expense itemization')
        records=rows(c.execute(READ[kind]+f' WHERE {SPECS[kind][1]}=? ORDER BY id DESC LIMIT ? OFFSET ?',(parent_id,limit,offset)))
        if kind in ('leave-handovers','voice-milestones'):
            for item in records: item['completed']=bool(item['completed_at'])
        if kind=='shift-coverage':
            for item in records:
                count=c.execute('''SELECT COUNT(*) AS n FROM shift_assignments a JOIN employees e ON e.id=a.employee_id JOIN departments d ON d.name=e.department WHERE a.shift_id=? AND a.work_day=? AND d.id=? AND e.account_active=1 AND e.account_deleted_at IS NULL''',(parent_id,str(item['effective_date']),item['department_id'])).fetchone()['n']
                item['scheduled_staff']=count
                item['coverage_state']='understaffed' if count<item['minimum_staff'] else 'overstaffed' if item['maximum_staff'] is not None and count>item['maximum_staff'] else 'within target'
        return [public_record(kind,r) for r in records]

def save(kind,pid,body,user,rid=None):
    table,fk,_,model,cols=SPECS[kind]
    try: parsed=model.model_validate(body)
    except ValidationError as exc: raise HTTPException(422,'; '.join(str(e['msg']) for e in exc.errors())) from exc
    values=parsed.model_dump(mode='json')
    with db() as c:
        write_lock(c,DB_ENGINE)
        if kind=='prerequisites':
            # Serialize graph changes (including concurrent opposite-direction links).
            c.execute('SELECT id FROM courses ORDER BY id'+lock_clause(DB_ENGINE)).fetchall()
        if kind in ('task-dependencies','goal-dependencies'):
            c.execute(f'SELECT id FROM {SPECS[kind][2]} ORDER BY id'+lock_clause(DB_ENGINE)).fetchall()
        parent_row=parent(c,kind,pid,True)
        prior=find(c,kind,pid,rid,True) if rid is not None else None
        if kind=='interview-proposals':
            if parent_row['status']!='Scheduled': raise HTTPException(409,'Only scheduled interviews accept proposal changes')
            if prior and prior['proposal_status']!='pending': raise HTTPException(409,'Finalized proposal is retained')
            if not prior and parsed.proposal_status!='pending': raise HTTPException(422,'New proposals must be pending')
            if parsed.proposal_status=='pending' and parsed.proposed_start<=datetime.now(timezone.utc).replace(tzinfo=None): raise HTTPException(422,'Proposed time must be in the future')
            values['proposed_start']=parsed.proposed_start.strftime('%Y-%m-%d %H:%M:%S')
            values['proposed_by']=prior['proposed_by'] if prior else user['id']
        if kind=='expense-lines':
            if parent_row['employee_id']==user['id']: raise HTTPException(403,'Cannot manage your own expense itemization')
            if parent_row['status']!='Pending': raise HTTPException(409,'Only pending claims can be itemized')
            if parsed.expense_date>date.today(): raise HTTPException(422,'Expense date cannot be in the future')
            if len(parent_row['currency'])!=3 or not parent_row['currency'].isalpha(): raise HTTPException(422,'Claim currency must be a three-letter code')
            total=sum((Decimal(str(i['amount'])) for i in c.execute('SELECT amount FROM expense_claim_line_items WHERE expense_id=? AND id<>?',(pid,rid or 0)).fetchall()),Decimal(0))
            if Decimal(str(total))+parsed.amount>Decimal(str(parent_row['amount'])): raise HTTPException(409,'Item total exceeds claim amount')
            values['currency']=parent_row['currency']
        if kind=='benefit-rules':
            if not parent_row['active']: raise HTTPException(409,'Inactive plan rules are read-only')
            if prior and prior['legacy_criteria']: raise HTTPException(409,'Existing structured criteria are read-only in this editor')
            values['criteria_json']=json.dumps({'manual_criteria':parsed.criteria_text},ensure_ascii=False)
            overlap=c.execute('SELECT id FROM benefit_plan_eligibility_rules WHERE plan_id=? AND lower(rule_name)=lower(?) AND id<>? AND effective_from<=? AND (effective_to IS NULL OR effective_to>=?)',(pid,parsed.rule_name,rid or 0,values['effective_to'] or '9999-12-31',values['effective_from'])).fetchone()
            if overlap: raise HTTPException(409,'Rule effective dates overlap')
        if prior and kind=='versions':
            allowed={'planned':('planned','released'),'released':('released','retired'),'retired':('retired',)}
            if parsed.lifecycle_state not in allowed[prior['lifecycle_state']]: raise HTTPException(409,'Version lifecycle cannot move backwards')
            if prior['lifecycle_state']=='planned' and parsed.lifecycle_state=='released' and c.execute("SELECT id FROM product_version_release_checklists WHERE version_id=? AND check_status NOT IN ('passed','waived') LIMIT 1",(rid,)).fetchone(): raise HTTPException(409,'Resolve pending or failed release checks before release')
            if prior['lifecycle_state']!='planned' and (parsed.version_label!=prior['version_label'] or values['released_on']!=str(prior['released_on'])): raise HTTPException(409,'Released version identity and date are immutable')
        if prior and kind=='milestones' and prior['status']=='complete' and parsed.status!='complete': raise HTTPException(409,'Completed milestones cannot be reopened by this editor')
        if kind=='allocations':
            emp=c.execute('SELECT id,account_active,account_deleted_at FROM employees WHERE id=?'+lock_clause(DB_ENGINE),(parsed.employee_id,)).fetchone()
            if not emp or not emp['account_active'] or emp['account_deleted_at']: raise HTTPException(422,'Select an active employee')
            # A given employee cannot hold overlapping allocation intervals in this project.
            conflict=c.execute('''SELECT id FROM project_catalog_team_allocations WHERE catalog_id=? AND employee_id=? AND id<>? AND starts_on<=? AND (ends_on IS NULL OR ends_on>=?)''',(pid,parsed.employee_id,rid or 0,values['ends_on'] or '9999-12-31',values['starts_on'])).fetchone()
            if conflict: raise HTTPException(409,'Employee already has an overlapping allocation in this project')
        if kind=='release-checks':
            if parent_row['lifecycle_state']!='planned': raise HTTPException(409,'Released or retired version checklist is immutable')
            if prior and prior['check_status']=='waived': raise HTTPException(409,'Existing waived check must be retained')
            if parsed.owner_id is not None:
                emp=c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(parsed.owner_id,)).fetchone()
                if not emp: raise HTTPException(422,'Select an active employee')
            cols=(*cols,'checked_at')
            values['checked_at']=None if parsed.check_status=='pending' else datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        if kind=='learning-units' and prior and parsed.unit_no!=prior['unit_no'] and c.execute('SELECT id FROM training_enrollment_unit_progress WHERE unit_id=? LIMIT 1',(rid,)).fetchone(): raise HTTPException(409,'Units with progress cannot be renumbered')
        if kind=='milestone-dependencies':
            if parent_row['status']=='complete': raise HTTPException(409,'Completed milestone dependencies are immutable')
            predecessor=c.execute('SELECT id FROM project_catalog_milestones WHERE id=? AND catalog_id=?'+lock_clause(DB_ENGINE),(parsed.predecessor_id,parent_row['catalog_id'])).fetchone()
            if not predecessor or parsed.predecessor_id==pid: raise HTTPException(422,'Choose another milestone from the same project')
            links=rows(c.execute('''SELECT d.milestone_id,d.predecessor_id FROM project_milestone_dependency_links d JOIN project_catalog_milestones m ON m.id=d.milestone_id WHERE m.catalog_id=? AND d.id<>?'''+lock_clause(DB_ENGINE),(parent_row['catalog_id'],rid or 0)))
            graph={}
            for link in links: graph.setdefault(link['milestone_id'],[]).append(link['predecessor_id'])
            visited=set(); pending=[parsed.predecessor_id]
            while pending:
                node=pending.pop()
                if node==pid: raise HTTPException(409,'Circular milestone dependency')
                if node not in visited: visited.add(node); pending.extend(graph.get(node,[]))
        if kind=='prerequisites':
            if parsed.prerequisite_id==pid or not c.execute('SELECT id FROM courses WHERE id=?',(parsed.prerequisite_id,)).fetchone(): raise HTTPException(422,'Choose another existing course')
            graph={}
            for link in rows(c.execute('SELECT course_id,prerequisite_id FROM training_course_prerequisites WHERE id<>?'+lock_clause(DB_ENGINE),(rid or 0,))):
                graph.setdefault(link['course_id'],[]).append(link['prerequisite_id'])
            pending=[parsed.prerequisite_id]; visited=set()
            while pending:
                node=pending.pop()
                if node==pid: raise HTTPException(409,'Circular course prerequisite')
                if node not in visited: visited.add(node); pending.extend(graph.get(node,[]))
        if kind=='shift-coverage' and not c.execute('SELECT id FROM departments WHERE id=?'+lock_clause(DB_ENGINE),(parsed.department_id,)).fetchone(): raise HTTPException(422,'Department not found')
        stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        if kind=='voice-milestones':
            if parent_row['reporter_id']==user['id']: raise HTTPException(403,'Cannot manage your own concern')
            if parent_row['status'] not in ('Submitted','In Review') or (prior and prior['completed_at']): raise HTTPException(409,'Resolved cases and completed milestones are retained')
            values['due_at']=parsed.due_at.strftime('%Y-%m-%d %H:%M:%S') if parsed.due_at else None
            values['completed_at']=stamp if parsed.completed else None
        if kind=='development-evidence':
            plan=c.execute('SELECT status FROM performance_development_plans WHERE id=?'+lock_clause(DB_ENGINE),(parent_row['plan_id'],)).fetchone()
            if not plan or plan['status']!='Active' or parent_row['completed_at'] or (prior and prior['review_status']!='pending'): raise HTTPException(409,'Reviewed evidence or completed milestones are retained')
            if prior and prior['evidence_reference']!=parsed.evidence_reference and parsed.review_status!='pending': raise HTTPException(422,'Save evidence changes before review')
            values['submitted_at']=prior['submitted_at'] if prior else stamp
        if kind=='asset-reservations':
            if prior and prior['reservation_status'] in ('rejected','cancelled'): raise HTTPException(409,'Finalized reservation history is retained')
            if prior and prior['reservation_status']=='approved' and (parsed.reservation_status not in ('approved','cancelled') or prior['employee_id']!=parsed.employee_id or str(prior['starts_at'])!=parsed.starts_at.strftime('%Y-%m-%d %H:%M:%S') or str(prior['ends_at'])!=parsed.ends_at.strftime('%Y-%m-%d %H:%M:%S')): raise HTTPException(409,'Cancel and create a new reservation to change an approved booking')
            values['starts_at']=parsed.starts_at.strftime('%Y-%m-%d %H:%M:%S'); values['ends_at']=parsed.ends_at.strftime('%Y-%m-%d %H:%M:%S')
            if parsed.reservation_status in ('pending','approved') and not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(parsed.employee_id,)).fetchone(): raise HTTPException(422,'Select an active employee')
            if parsed.reservation_status=='approved':
                asset=c.execute('SELECT status FROM assets WHERE id=?'+lock_clause(DB_ENGINE),(pid,)).fetchone()
                if asset['status']=='Maintenance': raise HTTPException(409,'Asset is in maintenance')
                if values['ends_at']<=stamp: raise HTTPException(422,'Cannot approve an expired reservation')
                if c.execute("SELECT id FROM asset_reservation_requests WHERE asset_id=? AND id<>? AND reservation_status='approved' AND starts_at<? AND ends_at>?"+lock_clause(DB_ENGINE),(pid,rid or 0,values['ends_at'],values['starts_at'])).fetchone(): raise HTTPException(409,'Approved reservation overlaps')
        if kind in ('task-dependencies','goal-dependencies'):
            if parent_row['status']=='Completed': raise HTTPException(409,'Completed record dependencies are retained')
            target=c.execute(f'SELECT * FROM {SPECS[kind][2]} WHERE id=?'+lock_clause(DB_ENGINE),(parsed.depends_on_id,)).fetchone()
            if not target or parsed.depends_on_id==pid: raise HTTPException(422,'Select another existing record')
            if kind=='task-dependencies' and parent_row['status']!='Open': raise HTTPException(409,'Only open tasks can change dependencies')
            graph={}
            for link in rows(c.execute(f'SELECT {fk},depends_on_id FROM {table} WHERE id<>?'+lock_clause(DB_ENGINE),(rid or 0,))):
                graph.setdefault(link[fk],[]).append(link['depends_on_id'])
            pending=[parsed.depends_on_id]; visited=set()
            while pending:
                node=pending.pop()
                if node==pid: raise HTTPException(409,'Circular dependency')
                if node not in visited: visited.add(node); pending.extend(graph.get(node,[]))
        if kind=='sla-pauses':
            if parent_row['employee_id']==user['id']: raise HTTPException(403,'HR reviewers cannot manage their own request pauses')
            if parent_row['status'] in ('Fulfilled','Declined'): raise HTTPException(409,'Finalized requests cannot change pauses')
            if prior and prior['resumed_at']: raise HTTPException(409,'Completed pause history is retained')
            for key in ('paused_at','resumed_at'):
                value=getattr(parsed,key); values[key]=value.strftime('%Y-%m-%d %H:%M:%S') if value else None
            if values['paused_at']>stamp or (values['resumed_at'] and values['resumed_at']>stamp): raise HTTPException(422,'Pause dates cannot be in the future')
            if c.execute('SELECT id FROM service_request_sla_pauses WHERE request_id=? AND id<>? AND paused_at<? AND (resumed_at IS NULL OR resumed_at>?)'+lock_clause(DB_ENGINE),(pid,rid or 0,values['resumed_at'] or '9999-12-31 23:59:59',values['paused_at'])).fetchone(): raise HTTPException(409,'Pause periods overlap')
        if kind in ('certificates','education-records','license-renewals') and parent_row['account_deleted_at']: raise HTTPException(409,'Deleted employee record is immutable')
        if kind=='certificates':
            if prior and prior['status']=='Revoked': raise HTTPException(409,'Revoked credentials are retained')
            cols=(*cols,'updated_at'); values['updated_at']=stamp
            if not prior: cols=(*cols,'created_by'); values['created_by']=user['id']
        if kind in ('education-records','license-renewals'):
            initial='Unverified' if kind=='education-records' else 'Pending'
            if prior and prior['verification_status']!=initial: raise HTTPException(409,'Reviewed record is immutable; create a new record for corrections')
            actor,when=('verified_by','verified_at') if kind=='education-records' else ('reviewer_id','reviewed_at')
            cols=(*cols,actor,when); values[actor]=user['id'] if parsed.verification_status!=initial else None; values[when]=stamp if values[actor] else None
        if kind=='job-skills':
            if parent_row['status']=='Closed': raise HTTPException(409,'Closed vacancy requirements are immutable')
            cols=(*cols,'updated_by','updated_at'); values.update(updated_by=user['id'],updated_at=stamp)
        if kind=='rating-scales' and parent_row['status']!='Draft': raise HTTPException(409,'Rating labels may only be configured in draft cycles')
        if kind=='appraisal-criteria':
            cycle=c.execute('SELECT status FROM performance_review_cycles WHERE id=?'+lock_clause(DB_ENGINE),(parent_row['cycle_id'],)).fetchone()
            if not cycle or cycle['status']!='Open' or parent_row['manager_submitted_at']: raise HTTPException(409,'Appraisal criteria may only be recorded before manager submission in an open cycle')
            weights=rows(c.execute('SELECT weight FROM performance_appraisal_rating_breakdown WHERE appraisal_id=? AND id<>?',(pid,rid or 0)))
            if sum((Decimal(str(w['weight'])) for w in weights),Decimal('0'))+parsed.weight>1: raise HTTPException(422,'Total criterion weight cannot exceed 1')

        if kind in ('position-history','skill-assessments','shift-availability') and parent_row['account_deleted_at']: raise HTTPException(409,'Deleted employee account is immutable')
        if kind=='position-history':
            if c.execute('SELECT id FROM employee_position_history WHERE employee_id=? AND id<>? AND effective_from<=? AND (effective_to IS NULL OR effective_to>=?)'+lock_clause(DB_ENGINE),(pid,rid or 0,values['effective_to'] or '9999-12-31',values['effective_from'])).fetchone(): raise HTTPException(409,'Position history dates overlap')
        if kind=='skill-assessments':
            values['assessed_at']=parsed.assessed_at.strftime('%Y-%m-%d %H:%M:%S') if parsed.assessed_at else None
            if values['assessed_at'] and values['assessed_at']>stamp: raise HTTPException(422,'Assessment date cannot be in the future')
        if kind=='shift-availability':
            if not parent_row['account_active'] or parent_row['account_deleted_at']: raise HTTPException(409,'Employee account is inactive')
            for key in ('starts_at','ends_at'): values[key]=getattr(parsed,key).strftime('%Y-%m-%d %H:%M:%S')
            if c.execute('SELECT id FROM shift_employee_availability_windows WHERE employee_id=? AND id<>? AND starts_at<? AND ends_at>?'+lock_clause(DB_ENGINE),(pid,rid or 0,values['ends_at'],values['starts_at'])).fetchone(): raise HTTPException(409,'Availability windows overlap')
        if kind=='onboarding-equipment':
            if parent_row['status']=='Completed': raise HTTPException(409,'Completed onboarding equipment is immutable')
            if prior and prior['request_status'] in ('delivered','cancelled'): raise HTTPException(409,'Finalized equipment request is immutable')
            if parsed.asset_id:
                asset=c.execute('SELECT id,employee_id,status FROM assets WHERE id=?'+lock_clause(DB_ENGINE),(parsed.asset_id,)).fetchone()
                if not asset or asset['employee_id']!=parent_row['employee_id'] or (parsed.request_status in ('allocated','delivered') and asset['status']!='Assigned'): raise HTTPException(422,'Select an asset assigned and in service for the onboarding employee')
                if parsed.request_status in ('allocated','delivered') and c.execute("SELECT id FROM onboarding_equipment_requests WHERE asset_id=? AND id<>? AND (request_status='allocated' OR (onboarding_id=? AND request_status='delivered'))"+lock_clause(DB_ENGINE),(parsed.asset_id,rid or 0,pid)).fetchone(): raise HTTPException(409,'Asset already allocated to an onboarding request')
        if kind=='checkin-agenda' and prior and prior['item_status']=='discussed': raise HTTPException(409,'Discussed agenda items are immutable')
        if kind=='leave-handovers':
            if parent_row['status']!='Approved': raise HTTPException(409,'Handovers require approved leave')
            if prior and prior['completed_at']: raise HTTPException(409,'Completed handover is immutable')
            if parsed.cover_employee_id==parent_row['employee_id'] or not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(parsed.cover_employee_id,)).fetchone(): raise HTTPException(422,'Select another active employee')
            if parsed.due_date and parsed.due_date>date.fromisoformat(str(parent_row['end_date'])): raise HTTPException(422,'Handover due date cannot exceed leave end')
            values['completed_at']=stamp if parsed.completed else None
        if kind=='orientation':
            if parent_row['status']=='Completed': raise HTTPException(409,'Reopen onboarding before changing sessions')
            if prior and prior['attendance_status']=='attended': raise HTTPException(409,'Attended sessions are immutable')
            values['starts_at']=parsed.starts_at.strftime('%Y-%m-%d %H:%M:%S')
            if parsed.attendance_status=='attended' and values['starts_at']>stamp: raise HTTPException(422,'Future sessions cannot be attended')
            cols=(*cols,'completed_at'); values['completed_at']=stamp if parsed.attendance_status=='attended' else None
        if kind=='job-channels':
            if parsed.publication_status=='published' and parent_row['status']!='Open': raise HTTPException(409,'Only open vacancies can be recorded as published')
            if prior and prior['published_at'] and parsed.channel_code!=prior['channel_code']: raise HTTPException(409,'Published channel identity is immutable')
            cols=(*cols,'published_at'); values['published_at']=(prior['published_at'] if prior and prior['published_at'] else stamp if parsed.publication_status=='published' else None)
        if kind in ('knowledge-transfer','access-revocation'):
            if parent_row['status']=='Closed': raise HTTPException(409,'Closed exits are immutable')
            employee_id=parsed.recipient_id if kind=='knowledge-transfer' else parsed.owner_id
            if employee_id is not None and (employee_id==parent_row['employee_id'] or not c.execute('SELECT id FROM employees WHERE id=? AND account_active=1 AND account_deleted_at IS NULL'+lock_clause(DB_ENGINE),(employee_id,)).fetchone()): raise HTTPException(422,'Choose another active employee')
            if kind=='knowledge-transfer':
                if prior and prior['status']=='accepted': raise HTTPException(409,'Accepted transfers are immutable')
                cols=(*cols,'accepted_at'); values['accepted_at']=stamp if parsed.status=='accepted' else None
            else:
                if prior and prior['revocation_status']!='pending': raise HTTPException(409,'Finalized access tasks are immutable')
                values['due_at']=parsed.due_at.strftime('%Y-%m-%d %H:%M:%S') if parsed.due_at else None
                cols=(*cols,'completed_at'); values['completed_at']=stamp if parsed.revocation_status=='completed' else None
        if kind=='milestones':
            cols=(*cols,'completed_at'); values['completed_at']=(prior.get('completed_at') if prior and prior['status']=='complete' else datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')) if parsed.status=='complete' else None
        try:
            if rid is None:
                result=c.execute(f'INSERT INTO {table} ({fk},{",".join(cols)}) VALUES ({",".join("?" for _ in range(len(cols)+1))})',(pid,*(values[k] for k in cols)))
                rid=result.lastrowid; action='create'
            else:
                c.execute(f'UPDATE {table} SET '+','.join(f'{k}=?' for k in cols)+f' WHERE {fk}=? AND id=?',(*(values[k] for k in cols),pid,rid)); action='update'
        except sqlite3.IntegrityError as exc: raise HTTPException(409,'Duplicate or conflicting record') from exc
        audit(c,user['id'],f'feature_records.{kind}.{action}',f'{pid}:{rid}')
        result=find(c,kind,pid,rid,True)
        if kind in ('leave-handovers','voice-milestones'): result['completed']=bool(result['completed_at'])
        return result

@app.post('/api/feature-records/{kind}/{parent_id}',status_code=201)
def create_record(kind:Kind,parent_id:int,body:dict,user=Depends(require_hr)):
    return save(kind,parent_id,body,user)
@app.put('/api/feature-records/{kind}/{parent_id}/{record_id}')
def update_record(kind:Kind,parent_id:int,record_id:int,body:dict,user=Depends(require_hr)):
    return save(kind,parent_id,body,user,record_id)
@app.delete('/api/feature-records/{kind}/{parent_id}/{record_id}')
def delete_record(kind:Kind,parent_id:int,record_id:int,confirm:Literal['DELETE']=Query(...),user=Depends(require_hr)):
    table,fk,*_=SPECS[kind]
    with db() as c:
        write_lock(c,DB_ENGINE)
        if kind=='prerequisites': c.execute('SELECT id FROM courses ORDER BY id'+lock_clause(DB_ENGINE)).fetchall()
        if kind in ('task-dependencies','goal-dependencies'):
            c.execute(f'SELECT id FROM {SPECS[kind][2]} ORDER BY id'+lock_clause(DB_ENGINE)).fetchall()
        parent_row=parent(c,kind,parent_id,True); record=find(c,kind,parent_id,record_id,True)
        if kind=='interview-proposals' and (parent_row['status']!='Scheduled' or record['proposal_status']!='pending'): raise HTTPException(409,'Only pending proposals on scheduled interviews may be deleted')
        if kind=='expense-lines':
            if parent_row['employee_id']==user['id']: raise HTTPException(403,'Cannot manage your own expense itemization')
            if parent_row['status']!='Pending': raise HTTPException(409,'Reviewed expense items are retained')
        if kind=='benefit-rules' and (not parent_row['active'] or record['legacy_criteria']): raise HTTPException(409,'Inactive or structured rules are retained')
        if kind=='voice-milestones':
            if parent_row['reporter_id']==user['id']: raise HTTPException(403,'Cannot manage your own concern')
            if parent_row['status'] not in ('Submitted','In Review') or record['completed_at']: raise HTTPException(409,'Completed history is retained')
        if kind=='development-evidence':
            plan=c.execute('SELECT status FROM performance_development_plans WHERE id=?'+lock_clause(DB_ENGINE),(parent_row['plan_id'],)).fetchone()
            if not plan or plan['status']!='Active' or parent_row['completed_at'] or record['review_status']!='pending': raise HTTPException(409,'Reviewed evidence is retained')
        if kind=='asset-reservations' and record['reservation_status']!='pending': raise HTTPException(409,'Only pending reservations may be deleted')
        if kind=='task-dependencies' and parent_row['status']!='Open': raise HTTPException(409,'Only open task dependencies can be deleted')
        if kind=='goal-dependencies' and parent_row['status']=='Completed': raise HTTPException(409,'Completed goal dependencies are retained')
        if kind=='sla-pauses':
            if parent_row['employee_id']==user['id']: raise HTTPException(403,'HR reviewers cannot manage their own request pauses')
            if record['resumed_at'] or parent_row['status'] in ('Fulfilled','Declined'): raise HTTPException(409,'Completed pause history is retained')
        if kind in ('certificates','education-records','license-renewals') and parent_row['account_deleted_at']: raise HTTPException(409,'Deleted employee record is immutable')
        if kind=='certificates' and record['status']=='Revoked': raise HTTPException(409,'Revoked credentials are retained')
        if kind=='education-records' and record['verification_status']!='Unverified': raise HTTPException(409,'Reviewed education is retained')
        if kind=='license-renewals' and record['verification_status']!='Pending': raise HTTPException(409,'Reviewed renewal is retained')
        if kind=='job-skills' and parent_row['status']=='Closed': raise HTTPException(409,'Closed vacancy requirements are immutable')
        if kind=='rating-scales' and parent_row['status']!='Draft': raise HTTPException(409,'Only draft cycle labels can be deleted')
        if kind=='appraisal-criteria':
            cycle=c.execute('SELECT status FROM performance_review_cycles WHERE id=?'+lock_clause(DB_ENGINE),(parent_row['cycle_id'],)).fetchone()
            if not cycle or cycle['status']!='Open' or parent_row['manager_submitted_at']: raise HTTPException(409,'Submitted or closed appraisal criteria are retained')

        if kind=='onboarding-equipment' and (parent_row['status']=='Completed' or record['request_status']!='requested'): raise HTTPException(409,'Only requested equipment under open onboarding may be deleted')
        if kind=='leave-handovers' and (parent_row['status']!='Approved' or record['completed_at']): raise HTTPException(409,'Only incomplete handovers under approved leave may be deleted')
        if kind=='checkin-agenda' and record['item_status']=='discussed': raise HTTPException(409,'Discussed agenda items are retained')
        if kind=='orientation' and (parent_row['status']=='Completed' or record['attendance_status']!='scheduled'): raise HTTPException(409,'Only scheduled sessions under open onboarding can be deleted')
        if kind=='job-channels' and (record['publication_status']!='draft' or record['published_at']): raise HTTPException(409,'Only unpublished draft channels can be deleted')
        if kind=='knowledge-transfer' and (parent_row['status']=='Closed' or record['status']!='pending'): raise HTTPException(409,'Only pending transfers under an open exit can be deleted')
        if kind=='access-revocation' and (parent_row['status']=='Closed' or record['revocation_status']!='pending'): raise HTTPException(409,'Only pending access tasks under an open exit can be deleted')
        if kind=='versions' and (record['lifecycle_state']!='planned' or c.execute('SELECT id FROM product_version_release_checklists WHERE version_id=? LIMIT 1',(record_id,)).fetchone()): raise HTTPException(409,'Only unused planned versions may be deleted; retire released versions instead')
        if kind=='milestones' and (record['status']=='complete' or c.execute('SELECT id FROM project_milestone_dependency_links WHERE milestone_id=? OR predecessor_id=? LIMIT 1',(record_id,record_id)).fetchone()): raise HTTPException(409,'Completed or linked milestones cannot be deleted')
        if kind=='release-checks' and (parent_row['lifecycle_state']!='planned' or record['check_status']!='pending'): raise HTTPException(409,'Only pending checks on planned versions can be deleted')
        if kind=='milestone-dependencies' and parent_row['status']=='complete': raise HTTPException(409,'Completed milestone dependencies are immutable')
        if kind=='learning-units' and c.execute('SELECT id FROM training_enrollment_unit_progress WHERE unit_id=? LIMIT 1',(record_id,)).fetchone(): raise HTTPException(409,'Learning unit has recorded progress')
        try: c.execute(f'DELETE FROM {table} WHERE {fk}=? AND id=?',(parent_id,record_id))
        except sqlite3.IntegrityError as exc: raise HTTPException(409,'Record is referenced by other data') from exc
        audit(c,user['id'],f'feature_records.{kind}.delete',f'{parent_id}:{record_id}')
    return {'deleted':True,'id':record_id}

class Satisfaction(Body):
    rating: int = Field(ge=1,le=5)
    comment_text: str = Field(default='',max_length=500)

def rating_request(c,request_id,user,write=False):
    item=c.execute('SELECT id,employee_id,status FROM service_requests WHERE id=?'+(lock_clause(DB_ENGINE) if write else ''),(request_id,)).fetchone()
    if not item or (item['employee_id']!=user['id'] and (write or user['role']!='admin')): raise HTTPException(404,'Request not found')
    return item

@app.get('/api/request-desk/requests/{request_id}/satisfaction')
def request_satisfaction(request_id:int,user=Depends(current_user)):
    with db() as c:
        item=rating_request(c,request_id,user)
        row=c.execute('SELECT id,rating,comment_text,created_at FROM service_request_satisfaction_ratings WHERE request_id=? AND employee_id=?',(request_id,item['employee_id'])).fetchone()
        return {'rating':dict(row) if row else None,'can_submit':item['employee_id']==user['id'] and item['status'] in ('Fulfilled','Declined') and not row}

@app.post('/api/request-desk/requests/{request_id}/satisfaction',status_code=201)
def submit_satisfaction(request_id:int,body:Satisfaction,user=Depends(current_user)):
    with db() as c:
        write_lock(c,DB_ENGINE)
        item=rating_request(c,request_id,user,True)
        if item['status'] not in ('Fulfilled','Declined'): raise HTTPException(409,'Only resolved requests can be rated')
        if c.execute('SELECT id FROM service_request_satisfaction_ratings WHERE request_id=? AND employee_id=?',(request_id,user['id'])).fetchone(): raise HTTPException(409,'Feedback already submitted')
        try: result=c.execute('INSERT INTO service_request_satisfaction_ratings(request_id,employee_id,rating,comment_text) VALUES(?,?,?,?)',(request_id,user['id'],body.rating,body.comment_text))
        except sqlite3.IntegrityError as exc: raise HTTPException(409,'Feedback already submitted') from exc
        audit(c,user['id'],'requestdesk.satisfaction.submitted',f'service_requests:{request_id}')
        return {'id':result.lastrowid,'rating':body.rating}
