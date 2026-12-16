from functools import wraps
from typing import Callable

from flask import request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models.operations import AuditLog
from app.models.user import User
from app.utils.responses import error_response


def get_current_user() -> User | None:
    """Resolve the currently authenticated User from JWT identity."""
    identity = get_jwt_identity()
    if not identity:
        return None
    return db.session.get(User, int(identity))


def require_roles(*allowed_roles: str) -> Callable:
    """Decorator enforcing JWT authentication, active/approved status, and RBAC roles."""

    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()
            if not user:
                return error_response("Authenticated user account was not found", 401)
            if not user.is_active:
                return error_response("Account is deactivated. Contact an administrator.", 403)
            if not user.is_approved:
                return error_response("Account is pending administrator approval.", 403)
            if allowed_roles and user.role not in allowed_roles:
                return error_response(
                    f"Access denied. Required role: {', '.join(allowed_roles)}",
                    403,
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def record_audit_log(
    actor_user_id: int | None,
    action: str,
    entity_type: str,
    entity_id: str | int | None = None,
    details: dict | None = None,
) -> AuditLog:
    """Persist an audit trail entry for security or data mutations."""
    entry = AuditLog(
        actor_user_id=actor_user_id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        details=details or {},
        ip_address=request.remote_addr if request else None,
    )
    db.session.add(entry)
    return entry
