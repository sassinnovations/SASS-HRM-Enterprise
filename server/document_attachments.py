"""Private attachments for the Employee documents register (not the personal vault)."""
import base64
import binascii
import io
import unicodedata
import zipfile
import zlib
from pathlib import PurePosixPath

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from operations_v09 import VAULT_PREFIX, scan_file, vault_cipher

MAX_BYTES = 5 * 1024 * 1024
MAX_BASE64 = ((MAX_BYTES + 2) // 3) * 4
FORMATS = ('PDF','DOCX','XLSX','PPTX','ODT','ODS','ODP','TXT','CSV','PNG','JPG','JPEG')
OOXML = {
    '.docx': ('word/document.xml', b'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'),
    '.xlsx': ('xl/workbook.xml', b'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'),
    '.pptx': ('ppt/presentation.xml', b'application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml'),
}
ODF = {
    '.odt': b'application/vnd.oasis.opendocument.text',
    '.ods': b'application/vnd.oasis.opendocument.spreadsheet',
    '.odp': b'application/vnd.oasis.opendocument.presentation',
}


class AttachmentIn(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    filename: str = Field(min_length=1,max_length=130)
    data_base64: str = Field(min_length=4,max_length=MAX_BASE64)


def validate_office(payload, extension):
    # Inspect only the directory and a bounded format marker. Never extract a package.
    if not payload.startswith(b'PK\x03\x04'):
        raise HTTPException(422,'Invalid Office document')
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as package:
            entries = package.infolist()
            if not entries or len(entries)>2048 or sum(item.file_size for item in entries)>50*1024*1024:
                raise ValueError
            names = {entry.filename.casefold() for entry in entries}
            if len(names)!=len(entries):
                raise ValueError
            for item in entries:
                parts = PurePosixPath(item.filename).parts
                if (item.flag_bits & 1 or not parts or item.filename.startswith('/') or
                    '..' in parts or '\\' in item.filename or ':' in item.filename):
                    raise ValueError
            if any('vbaproject' in name or 'macrosheets/' in name or 'activex/' in name or
                   '/embeddings/' in name or name.startswith(('basic/','scripts/')) for name in names):
                raise ValueError
            if extension in OOXML:
                main, marker = OOXML[extension]
                manifest = package.getinfo('[Content_Types].xml')
                if main not in names or manifest.file_size>128*1024:
                    raise ValueError
                with package.open(manifest) as source:
                    declared = source.read(128*1024+1)
                if len(declared)>128*1024 or marker not in declared or b'macroenabled' in declared.lower():
                    raise ValueError
            else:
                mime = package.getinfo('mimetype')
                if mime.file_size>128 or 'content.xml' not in names:
                    raise ValueError
                with package.open(mime) as source:
                    if source.read(129) != ODF[extension]:
                        raise ValueError
                manifest = package.getinfo('META-INF/manifest.xml')
                if manifest.file_size>128*1024:
                    raise ValueError
                with package.open(manifest) as source:
                    declaration = source.read(128*1024+1)
                if len(declaration)>128*1024 or b'encryption-data' in declaration:
                    raise ValueError
    except (OSError, KeyError, ValueError, EOFError, RuntimeError, NotImplementedError, zlib.error, zipfile.BadZipFile) as exc:
        raise HTTPException(422,'Invalid or unsupported Office file. Upload an unprotected document without macros or embedded files.') from exc


def protect_attachment(value):
    if value is None:
        return None
    if isinstance(value, dict) and isinstance(value.get('data_base64'),str) and len(value['data_base64']) > MAX_BASE64:
        raise HTTPException(413,'Document file must be at most 5 MiB')
    try:
        item = AttachmentIn.model_validate(value)
    except ValidationError as exc:
        # Do not reflect a malformed private file body in the API response.
        raise HTTPException(422,'Invalid document attachment') from exc
    name = item.filename
    if (name!=name.strip() or name.startswith('.') or any(c in '/\\:*?"<>|' or
            unicodedata.category(c).startswith('C') for c in name)):
        raise HTTPException(422,'Use a plain filename without path separators or special control characters')
    extension = PurePosixPath(name).suffix.lower()
    if extension[1:].upper() not in FORMATS:
        raise HTTPException(422,'Unsupported document type. Choose '+', '.join(FORMATS)+'.')
    try:
        payload = base64.b64decode(item.data_base64,validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(422,'Invalid document file data') from exc
    if not payload or len(payload)>MAX_BYTES:
        raise HTTPException(413,'Document file must be between 1 byte and 5 MiB')
    if extension in OOXML or extension in ODF:
        validate_office(payload,extension)
    elif extension in ('.txt','.csv'):
        try:
            decoded = payload.decode('utf-8-sig')
            if any(unicodedata.category(c)=='Cc' and c not in '\t\n\r' for c in decoded):
                raise ValueError
        except (UnicodeError,ValueError) as exc:
            raise HTTPException(422,'Text and CSV files must be UTF-8 text') from exc
    else:
        signatures = {'.pdf':b'%PDF-', '.png':b'\x89PNG\r\n\x1a\n',
                      '.jpg':b'\xff\xd8\xff', '.jpeg':b'\xff\xd8\xff'}
        if not payload.startswith(signatures[extension]):
            raise HTTPException(422,'File contents do not match the file extension')
    cipher = vault_cipher()
    scan_file(payload)
    return name, len(payload), VAULT_PREFIX+cipher.encrypt(payload)
