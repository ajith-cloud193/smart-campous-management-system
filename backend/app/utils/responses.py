from math import ceil
from typing import Any

from flask import jsonify, request


def success_response(data: Any = None, message: str = "Success", status_code: int = 200, meta: dict | None = None):
    """Consistent JSON success envelope."""
    payload = {
        "success": True,
        "message": message,
        "data": data,
    }
    if meta is not None:
        payload["meta"] = meta
    return jsonify(payload), status_code


def error_response(message: str, status_code: int = 400, errors: Any = None):
    """Consistent JSON error envelope."""
    payload = {
        "success": False,
        "message": message,
    }
    if errors is not None:
        payload["errors"] = errors
    return jsonify(payload), status_code


def paginate_query(query, serializer=None, default_per_page: int = 20, max_per_page: int = 100):
    """Apply page/per_page query pagination and return items plus metadata."""
    try:
        page = max(1, int(request.args.get("page", 1)))
    except (TypeError, ValueError):
        page = 1
    try:
        per_page = min(max_per_page, max(1, int(request.args.get("per_page", default_per_page))))
    except (TypeError, ValueError):
        per_page = default_per_page

    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    serialized = [serializer(item) if serializer else item.to_dict() for item in items]
    total_pages = ceil(total / per_page) if total > 0 else 1

    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
    }
    return serialized, meta
