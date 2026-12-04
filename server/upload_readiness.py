"""Read-only administrator view of supported upload workflows."""
from fastapi import Depends, HTTPException, Response
from main import app, db, require_hr, DB_ENGINE
import ai_copilot
import biometric_attendance
import candidate_library
import data_quality_import
import document_attachments
import job_descriptions
import module_excel_center
import operations_v09
import profile_v29


@app.get('/api/admin/uploads/readiness')
def upload_readiness(response: Response, user=Depends(require_hr)):
    response.headers['Cache-Control'] = 'private, no-store'
    with db() as conn:
        try:
            settings = data_quality_import._get_settings(conn)
        except HTTPException as exc:
            if exc.status_code != 500:
                raise
            settings = None
    hris_detail = ('Uses saved mapping, worksheet and duplicate policy. Imports create inactive accounts.'
                   if settings is not None else 'Saved settings require repair before employee imports.')
    if settings is not None and DB_ENGINE != 'mysql':
        hris_detail += ' The production web form does not write to a test database.'
    camera_enabled, camera_detail = biometric_attendance.photo_readiness()
    vault = operations_v09.vault_status(user)

    def workflow(key, name, page, formats, size, count, status, detail):
        return dict(key=key, name=name, page=page, formats=formats, max_bytes=size,
                    max_rows=count, status=status, detail=detail)

    return {'database_engine': DB_ENGINE, 'backend_version': app.version, 'workflows': [
        workflow('hris', 'Employee HRIS import', 'dataquality', ['CSV','XLSX'],
                 data_quality_import.MAX_BYTES, settings.max_rows if settings else None,
                 'Available' if settings and DB_ENGINE == 'mysql' else 'Test only' if settings else 'Needs attention',
                 hris_detail),
        workflow('candidates', 'Candidate workbook import', 'candidatesearch', ['XLSX'],
                 candidate_library.MAX_UPLOAD, candidate_library.MAX_ROWS, 'Available',
                 'Managers and HR can import and archive a workbook. Identical files are not imported twice.'),
        workflow('jd', 'Job descriptions', 'recruitment', ['CSV','XLSX'],
                 job_descriptions.MAX_UPLOAD, job_descriptions.MAX_IMPORT_ROWS, 'Available',
                 'HR previews and confirms. Hosting and database limits can be lower than application limits.'),
        workflow('masters', 'Excel master-record imports', 'excelcenter', ['CSV','XLSX'],
                 module_excel_center.MAX_UPLOAD_BYTES, module_excel_center.MAX_ROWS, 'Available',
                 'Create-only for offices, task templates and service categories. No existing records are overwritten.'),
        workflow('knowledge', 'AI Knowledge Studio', 'assistant', ['CSV'],
                 ai_copilot.KNOWLEDGE_CSV_MAX_BYTES, ai_copilot.KNOWLEDGE_IMPORT_MAX_ROWS, 'Available',
                 'Browser CSV upload creates drafts after HR reviews and confirms.'),
        workflow('profile', 'Profile photo', 'profile', ['JPEG','PNG','WebP'],
                 profile_v29.MAX_UPLOAD_BYTES, None, 'Available',
                 'Static images only. The server resizes and re-encodes photos before saving.'),
        workflow('attendance', 'Attendance photo', 'attendance', ['JPEG','PNG','WebP'],
                 biometric_attendance.MAX_IMAGE_BYTES, None, 'Available' if camera_enabled else 'Not enabled',
                 camera_detail + (' Browser camera permission and consent are still required.' if camera_enabled else '')),
        workflow('document-register', 'Employee document attachments', 'documents', list(document_attachments.FORMATS),
                 document_attachments.MAX_BYTES, None, 'Available' if vault['enabled'] else 'Not enabled',
                 vault['message']+' Registering without an attachment is still available.'),
        workflow('vault', 'Secure document vault', 'vault', ['PDF','PNG','JPEG','TXT'],
                 operations_v09.MAX_BYTES, None, 'Available' if vault['enabled'] else 'Not enabled',
                 vault['message']),
    ], 'note': 'These checks show application settings and configuration, not a test upload or a guarantee about hosting limits.'}
