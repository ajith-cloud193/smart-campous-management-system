from flask import Blueprint, request
from sqlalchemy import func

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Course, Department, Subject, SystemSetting
from app.models.assessment import Attendance, Mark, Result
from app.models.operations import AuditLog, Fee, LeaveRequest
from app.models.user import Faculty, Student, User
from app.services.notification_service import create_notification
from app.utils.responses import error_response, paginate_query, success_response

admin_bp = Blueprint("admin", __name__, url_prefix="/api/v1/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@require_roles("admin")
def admin_dashboard():
    """Real database-backed executive KPIs and analytics for Administrator Portal."""
    total_students = Student.query.count()
    total_faculty = Faculty.query.count()
    total_departments = Department.query.count()
    total_courses = Course.query.count()
    total_subjects = Subject.query.count()
    pending_approvals = User.query.filter_by(is_approved=False).count()
    pending_leaves = LeaveRequest.query.filter_by(status="pending").count()

    total_att = Attendance.query.count()
    present_att = Attendance.query.filter(Attendance.status.in_(["present", "late", "excused"])).count()
    attendance_rate = round((present_att / total_att) * 100, 1) if total_att > 0 else 0.0

    fee_billed = db.session.query(func.coalesce(func.sum(Fee.amount), 0.0)).scalar() or 0.0
    fee_collected = db.session.query(func.coalesce(func.sum(Fee.paid_amount), 0.0)).scalar() or 0.0

    # Department-wise student & GPA analytics
    dept_analytics = []
    for dept in Department.query.order_by(Department.name).all():
        dept_students = Student.query.filter_by(department_id=dept.id).all()
        avg_cgpa = round(sum(s.cgpa for s in dept_students) / len(dept_students), 2) if dept_students else 0.0
        dept_analytics.append(
            {
                "department": dept.code,
                "name": dept.name,
                "students": len(dept_students),
                "faculty": Faculty.query.filter_by(department_id=dept.id).count(),
                "avg_cgpa": avg_cgpa,
            }
        )

    # Attendance trend by date (last 10 recorded dates)
    att_rows = (
        db.session.query(Attendance.date, Attendance.status, func.count(Attendance.id))
        .group_by(Attendance.date, Attendance.status)
        .order_by(Attendance.date.desc())
        .limit(40)
        .all()
    )
    trend_map = {}
    for dt, st, cnt in att_rows:
        key = dt.isoformat()
        trend_map.setdefault(key, {"date": key, "present": 0, "absent": 0, "total": 0})
        trend_map[key]["total"] += cnt
        if st in ("present", "late", "excused"):
            trend_map[key]["present"] += cnt
        else:
            trend_map[key]["absent"] += cnt
    attendance_trend = sorted(trend_map.values(), key=lambda x: x["date"])[-10:]
    for row in attendance_trend:
        row["rate"] = round((row["present"] / row["total"]) * 100, 1) if row["total"] else 0.0

    recent_audits = [a.to_dict() for a in AuditLog.query.order_by(AuditLog.created_at.desc()).limit(8).all()]

    return success_response(
        {
            "kpis": {
                "total_students": total_students,
                "total_faculty": total_faculty,
                "total_departments": total_departments,
                "total_courses": total_courses,
                "total_subjects": total_subjects,
                "pending_approvals": pending_approvals,
                "pending_leaves": pending_leaves,
                "attendance_rate": attendance_rate,
                "fee_billed": round(float(fee_billed), 2),
                "fee_collected": round(float(fee_collected), 2),
                "fee_collection_rate": round((float(fee_collected) / float(fee_billed)) * 100, 1) if fee_billed > 0 else 0.0,
            },
            "department_analytics": dept_analytics,
            "attendance_trend": attendance_trend,
            "recent_audits": recent_audits,
        },
        "Admin dashboard analytics loaded",
    )


@admin_bp.route("/users", methods=["GET"])
@require_roles("admin")
def list_users():
    role = request.args.get("role")
    approved = request.args.get("approved")
    active = request.args.get("active")
    search = (request.args.get("search") or "").strip()

    query = User.query
    if role:
        query = query.filter_by(role=role)
    if approved in ("true", "false"):
        query = query.filter_by(is_approved=(approved == "true"))
    if active in ("true", "false"):
        query = query.filter_by(is_active=(active == "true"))
    if search:
        like = f"%{search}%"
        query = query.filter((User.full_name.ilike(like)) | (User.email.ilike(like)))

    items, meta = paginate_query(query.order_by(User.created_at.desc()))
    return success_response(items, "Users fetched", meta=meta)


@admin_bp.route("/users/<int:user_id>/approve", methods=["PUT"])
@require_roles("admin")
def approve_user(user_id: int):
    target = db.session.get(User, user_id)
    if not target:
        return error_response("User not found", 404)
    data = request.get_json(silent=True) or {}
    approved = bool(data.get("is_approved", True))
    target.is_approved = approved
    if approved:
        create_notification(
            target.id,
            "Account Approved",
            "Your Smart Campus account has been approved by an administrator.",
            notification_type="approval",
            link=f"/{target.role}",
        )
    record_audit_log(get_current_user().id, "USER_APPROVAL_UPDATED", "User", target.id, {"is_approved": approved})
    db.session.commit()
    return success_response(target.to_dict(), f"User {'approved' if approved else 'marked pending'}")


@admin_bp.route("/users/<int:user_id>/status", methods=["PUT"])
@require_roles("admin")
def toggle_user_status(user_id: int):
    target = db.session.get(User, user_id)
    if not target:
        return error_response("User not found", 404)
    actor = get_current_user()
    if target.id == actor.id:
        return error_response("You cannot deactivate your own administrator account", 400)
    data = request.get_json(silent=True) or {}
    if "is_active" in data:
        target.is_active = bool(data["is_active"])
    if "role" in data and data["role"] in ("student", "faculty", "admin"):
        target.role = data["role"]
    record_audit_log(actor.id, "USER_STATUS_UPDATED", "User", target.id, {"is_active": target.is_active, "role": target.role})
    db.session.commit()
    return success_response(target.to_dict(), "User status updated")


@admin_bp.route("/students", methods=["GET"])
@require_roles("admin", "faculty")
def list_students():
    search = (request.args.get("search") or "").strip()
    dept_id = request.args.get("department_id", type=int)
    semester = request.args.get("semester", type=int)

    query = Student.query.join(User)
    if dept_id:
        query = query.filter(Student.department_id == dept_id)
    if semester:
        query = query.filter(Student.semester == semester)
    if search:
        like = f"%{search}%"
        query = query.filter((User.full_name.ilike(like)) | (User.email.ilike(like)) | (Student.student_code.ilike(like)))

    items, meta = paginate_query(query.order_by(Student.student_code))
    return success_response(items, "Students fetched", meta=meta)


@admin_bp.route("/faculty", methods=["GET"])
@require_roles("admin")
def list_faculty():
    search = (request.args.get("search") or "").strip()
    dept_id = request.args.get("department_id", type=int)

    query = Faculty.query.join(User)
    if dept_id:
        query = query.filter(Faculty.department_id == dept_id)
    if search:
        like = f"%{search}%"
        query = query.filter((User.full_name.ilike(like)) | (User.email.ilike(like)) | (Faculty.employee_code.ilike(like)))

    items, meta = paginate_query(query.order_by(Faculty.employee_code))
    return success_response(items, "Faculty fetched", meta=meta)


@admin_bp.route("/audit-logs", methods=["GET"])
@require_roles("admin")
def list_audit_logs():
    entity_type = request.args.get("entity_type")
    action = request.args.get("action")
    query = AuditLog.query
    if entity_type:
        query = query.filter_by(entity_type=entity_type)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    items, meta = paginate_query(query.order_by(AuditLog.created_at.desc()), default_per_page=25)
    return success_response(items, "Audit logs fetched", meta=meta)


@admin_bp.route("/settings", methods=["GET"])
@require_roles("admin")
def get_settings():
    settings = [s.to_dict() for s in SystemSetting.query.order_by(SystemSetting.category, SystemSetting.key).all()]
    return success_response(settings, "System settings fetched")


@admin_bp.route("/settings", methods=["PUT"])
@require_roles("admin")
def update_settings():
    data = request.get_json(silent=True) or {}
    items = data.get("settings") or ([data] if "key" in data else [])
    if not items:
        return error_response("Provide settings array or key/value pair", 400)
    updated = []
    for item in items:
        key = (item.get("key") or "").strip()
        if not key:
            continue
        setting = SystemSetting.query.filter_by(key=key).first()
        if not setting:
            setting = SystemSetting(key=key, value=str(item.get("value", "")), category=item.get("category", "general"), description=item.get("description"))
            db.session.add(setting)
        else:
            setting.value = str(item.get("value", setting.value))
            if "description" in item:
                setting.description = item["description"]
        updated.append(setting)
    record_audit_log(get_current_user().id, "SETTINGS_UPDATED", "SystemSetting", "batch", {"keys": [s.key for s in updated]})
    db.session.commit()
    return success_response([s.to_dict() for s in updated], "System settings updated")
