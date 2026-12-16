import os
import uuid
from datetime import date, datetime

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


def is_allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config.get("ALLOWED_EXTENSIONS", set())


def save_uploaded_file(file_storage: FileStorage | None, subfolder: str = "general") -> tuple[str | None, str | None]:
    """Validate and save uploaded file inside UPLOAD_FOLDER/<subfolder>, returning (url_path, original_name)."""
    if not file_storage or not file_storage.filename:
        return None, None
    original_name = secure_filename(file_storage.filename)
    if not is_allowed_file(original_name):
        raise ValueError("Unsupported file extension")

    ext = original_name.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_root = current_app.config["UPLOAD_FOLDER"]
    target_dir = os.path.join(upload_root, subfolder)
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, unique_name)
    file_storage.save(target_path)
    return f"/api/v1/files/{subfolder}/{unique_name}", original_name


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return date.fromisoformat(str(value)[:10])


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    cleaned = str(value).replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    return dt.replace(tzinfo=None)
