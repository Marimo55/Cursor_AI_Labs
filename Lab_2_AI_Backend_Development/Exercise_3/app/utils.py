import os
import re
import secrets
from datetime import datetime, timezone
from email_validator import EmailNotValidError, validate_email

import bleach
from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.errors import ValidationError
from app.models import CATEGORIES, PRIORITIES

SUBJECT_REGEX = re.compile(r"^[A-Za-z0-9\s\.,!?\-:;'\"()/#&]+$")
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"}
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_FILES = 3


SIGNATURES = {
    ".pdf": [b"%PDF"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".doc": [bytes.fromhex("D0CF11E0")],
    ".docx": [b"PK\x03\x04"],
}


def sanitize_html(value: str) -> str:
    return bleach.clean(value.strip(), tags=[], attributes={}, strip=True)


def validate_customer_email(email: str) -> str:
    try:
        res = validate_email(email, check_deliverability=False)
        return res.normalized
    except EmailNotValidError as exc:
        raise ValidationError(errors={"customer_email": [str(exc)]}) from exc


def validate_ticket_payload(payload):
    errors = {}

    subject = (payload.get("subject") or "").strip()
    if not subject:
        errors.setdefault("subject", []).append("Subject is required")
    else:
        if len(subject) < 5 or len(subject) > 200:
            errors.setdefault("subject", []).append("Subject must be 5-200 characters")
        if not SUBJECT_REGEX.match(subject):
            errors.setdefault("subject", []).append("Subject contains invalid characters")

    description = (payload.get("description") or "").strip()
    if not description:
        errors.setdefault("description", []).append("Description is required")
    elif len(description) < 20 or len(description) > 5000:
        errors.setdefault("description", []).append("Description must be 20-5000 characters")

    priority = payload.get("priority", "medium")
    if priority not in PRIORITIES:
        errors.setdefault("priority", []).append(f"Priority must be one of: {', '.join(PRIORITIES)}")

    category = payload.get("category")
    if category not in CATEGORIES:
        errors.setdefault("category", []).append(f"Category must be one of: {', '.join(CATEGORIES)}")

    customer_email = (payload.get("customer_email") or "").strip()
    if not customer_email:
        errors.setdefault("customer_email", []).append("Customer email is required")
    else:
        try:
            payload["customer_email"] = validate_customer_email(customer_email)
        except ValidationError as exc:
            errors.update(exc.errors)

    if errors:
        raise ValidationError(errors=errors)

    payload["subject"] = sanitize_html(subject)
    payload["description"] = sanitize_html(description)
    return payload


def validate_attachments(files):
    files = files or []
    if len(files) > MAX_FILES:
        raise ValidationError(errors={"attachments": [f"Maximum {MAX_FILES} files allowed"]})

    validated = []
    for f in files:
        if not isinstance(f, FileStorage):
            raise ValidationError(errors={"attachments": ["Invalid file upload"]})
        filename = secure_filename(f.filename or "")
        ext = os.path.splitext(filename.lower())[1]
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(errors={"attachments": [f"File type not allowed: {filename}"]})

        data = f.read()
        f.seek(0)
        if len(data) > MAX_FILE_SIZE:
            raise ValidationError(errors={"attachments": [f"{filename} exceeds 5MB"]})

        signatures = SIGNATURES.get(ext, [])
        if signatures and not any(data.startswith(sig) for sig in signatures):
            raise ValidationError(errors={"attachments": [f"File content does not match extension: {filename}"]})

        validated.append((f, filename, ext, len(data)))

    return validated


def save_attachments(ticket_id, comment_id, files):
    from app.extensions import db
    from app.models import Attachment

    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)

    created = []
    for f, filename, ext, size in validate_attachments(files):
        token = secrets.token_hex(8)
        final_name = f"{ticket_id}_{token}_{filename}"
        path = os.path.join(upload_dir, final_name)
        f.save(path)

        attachment = Attachment(
            ticket_id=ticket_id,
            comment_id=comment_id,
            filename=filename,
            file_path=path,
            file_size=size,
            file_type=ext,
        )
        db.session.add(attachment)
        created.append(attachment)

    return created


def generate_ticket_number(seq):
    return f"TICK-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{seq:04d}"


def now_utc():
    return datetime.now(timezone.utc)
