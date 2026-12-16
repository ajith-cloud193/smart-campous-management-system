import uuid

from flask import Blueprint, request
from marshmallow import ValidationError

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.base import utc_now
from app.models.operations import (
    Announcement,
    CommunicationMessage,
    Fee,
    LeaveRequest,
    Notification,
    Payment,
)
from app.models.user import Student, User
from app.schemas.academic_schema import AnnouncementSchema, FeeSchema, LeaveRequestSchema
from app.services.notification_service import create_notification
from app.utils.responses import error_response, paginate_query, success_response

operations_bp = Blueprint("operations", __name__, url_prefix="/api/v1")


# ---------- Fees & Payments ----------
@operations_bp.route("/fees", methods=["GET"])
@require_roles()
def list_fees():
    user = get_current_user()
    query = Fee.query
    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        query = query.filter_by(student_id=user.student_profile.id)
    elif request.args.get("student_id", type=int):
        query = query.filter_by(student_id=request.args.get("student_id", type=int))

    status = request.args.get("status")
    if status:
        query = query.filter_by(status=status)

    items, meta = paginate_query(query.order_by(Fee.due_date.asc()))
    for item in items:
        fee_obj = db.session.get(Fee, item["id"])
        item["payments"] = [p.to_dict() for p in fee_obj.payments] if fee_obj else []
    return success_response(items, "Fee records fetched", meta=meta)


@operations_bp.route("/fees", methods=["POST"])
@require_roles("admin")
def create_fee():
    try:
        payload = FeeSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    student = db.session.get(Student, payload["student_id"])
    if not student:
        return error_response("Student not found", 404)

    fee = Fee(
        student_id=student.id,
        title=payload["title"].strip(),
        semester=payload["semester"],
        amount=payload["amount"],
        due_date=payload["due_date"],
        status="pending",
    )
    db.session.add(fee)
    db.session.flush()
    if student.user_id:
        create_notification(
            student.user_id,
            "New Fee Invoice Issued",
            f"{fee.title}: ${fee.amount:.2f} due by {fee.due_date.isoformat()}",
            notification_type="fee",
            link="/student/fees",
        )
    record_audit_log(get_current_user().id, "FEE_CREATED", "Fee", fee.id)
    db.session.commit()
    return success_response(fee.to_dict(), "Fee invoice created", 201)


@operations_bp.route("/fees/<int:fee_id>/pay", methods=["POST"])
@require_roles("student", "admin")
def pay_fee(fee_id: int):
    fee = db.session.get(Fee, fee_id)
    if not fee:
        return error_response("Fee record not found", 404)
    user = get_current_user()
    if user.role == "student" and (not user.student_profile or fee.student_id != user.student_profile.id):
        return error_response("You can only pay your own fee invoices", 403)

    data = request.get_json(silent=True) or {}
    remaining = max(0.0, round(fee.amount - fee.paid_amount, 2))
    if remaining <= 0:
        return error_response("This fee invoice is already paid in full", 400)

    try:
        pay_amount = float(data.get("amount", remaining))
    except (TypeError, ValueError):
        return error_response("Invalid payment amount", 400)
    if pay_amount <= 0 or pay_amount > remaining + 0.01:
        return error_response(f"Payment amount must be between 0.01 and {remaining}", 400)

    payment = Payment(
        fee_id=fee.id,
        amount=round(pay_amount, 2),
        payment_method=data.get("payment_method", "online"),
        transaction_ref=f"TXN-{uuid.uuid4().hex[:10].upper()}",
        recorded_by_user_id=user.id,
    )
    db.session.add(payment)
    fee.paid_amount = round(fee.paid_amount + pay_amount, 2)
    fee.status = "paid" if fee.paid_amount >= fee.amount - 0.01 else "partial"

    if fee.student and fee.student.user_id:
        create_notification(
            fee.student.user_id,
            "Payment Confirmed",
            f"Payment of ${pay_amount:.2f} received ({payment.transaction_ref}).",
            notification_type="fee",
            link="/student/fees",
        )
    record_audit_log(user.id, "FEE_PAYMENT", "Payment", payment.transaction_ref, {"fee_id": fee.id, "amount": pay_amount})
    db.session.commit()
    return success_response({"fee": fee.to_dict(), "payment": payment.to_dict()}, "Payment processed successfully", 201)


# ---------- Leave Requests ----------
@operations_bp.route("/leaves", methods=["GET"])
@require_roles()
def list_leaves():
    user = get_current_user()
    query = LeaveRequest.query
    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        query = query.filter_by(student_id=user.student_profile.id)

    status = request.args.get("status")
    if status:
        query = query.filter_by(status=status)

    items, meta = paginate_query(query.order_by(LeaveRequest.created_at.desc()))
    return success_response(items, "Leave requests fetched", meta=meta)


@operations_bp.route("/leaves", methods=["POST"])
@require_roles("student")
def create_leave_request():
    user = get_current_user()
    if not user.student_profile:
        return error_response("Student profile not found", 404)
    try:
        payload = LeaveRequestSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    if payload["end_date"] < payload["start_date"]:
        return error_response("end_date must be on or after start_date", 400)

    leave = LeaveRequest(
        student_id=user.student_profile.id,
        leave_type=payload["leave_type"],
        start_date=payload["start_date"],
        end_date=payload["end_date"],
        reason=payload["reason"].strip(),
        status="pending",
    )
    db.session.add(leave)
    db.session.flush()

    reviewers = User.query.filter(User.role.in_(["faculty", "admin"]), User.is_active.is_(True)).limit(5).all()
    for rev in reviewers:
        create_notification(
            rev.id,
            "New Leave Request",
            f"{user.full_name} requested {leave.leave_type} leave ({leave.start_date} to {leave.end_date}).",
            notification_type="leave",
            link=f"/{rev.role}/leaves",
        )
    record_audit_log(user.id, "LEAVE_REQUESTED", "LeaveRequest", leave.id)
    db.session.commit()
    return success_response(leave.to_dict(), "Leave request submitted", 201)


@operations_bp.route("/leaves/<int:leave_id>/review", methods=["PUT"])
@require_roles("faculty", "admin")
def review_leave_request(leave_id: int):
    leave = db.session.get(LeaveRequest, leave_id)
    if not leave:
        return error_response("Leave request not found", 404)
    data = request.get_json(silent=True) or {}
    decision = data.get("status")
    if decision not in ("approved", "rejected"):
        return error_response("status must be 'approved' or 'rejected'", 400)

    user = get_current_user()
    leave.status = decision
    leave.review_remarks = data.get("review_remarks", "")
    leave.reviewed_by_user_id = user.id
    leave.reviewed_at = utc_now()

    if leave.student and leave.student.user_id:
        create_notification(
            leave.student.user_id,
            f"Leave Request {decision.capitalize()}",
            f"Your {leave.leave_type} leave request was {decision} by {user.full_name}.",
            notification_type="leave",
            link="/student/leaves",
        )
    record_audit_log(user.id, "LEAVE_REVIEWED", "LeaveRequest", leave.id, {"status": decision})
    db.session.commit()
    return success_response(leave.to_dict(), f"Leave request {decision}")


# ---------- Announcements ----------
@operations_bp.route("/announcements", methods=["GET"])
@require_roles()
def list_announcements():
    user = get_current_user()
    query = Announcement.query
    if user.role != "admin":
        query = query.filter(Announcement.target_role.in_(["all", user.role]))
    priority = request.args.get("priority")
    if priority:
        query = query.filter_by(priority=priority)
    items, meta = paginate_query(query.order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc()))
    return success_response(items, "Announcements fetched", meta=meta)


@operations_bp.route("/announcements", methods=["POST"])
@require_roles("faculty", "admin")
def create_announcement():
    try:
        payload = AnnouncementSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    user = get_current_user()
    ann = Announcement(
        title=payload["title"].strip(),
        content=payload["content"].strip(),
        category=payload["category"],
        priority=payload["priority"],
        target_role=payload["target_role"],
        department_id=payload.get("department_id"),
        is_pinned=payload["is_pinned"],
        author_user_id=user.id,
    )
    db.session.add(ann)
    db.session.flush()

    target_users_q = User.query.filter_by(is_active=True, is_approved=True)
    if ann.target_role != "all":
        target_users_q = target_users_q.filter_by(role=ann.target_role)
    for target_u in target_users_q.all():
        if target_u.id != user.id:
            create_notification(
                target_u.id,
                f"Notice: {ann.title}",
                ann.content[:140],
                notification_type="announcement",
                link=f"/{target_u.role}/announcements",
            )

    record_audit_log(user.id, "ANNOUNCEMENT_CREATED", "Announcement", ann.id)
    db.session.commit()
    return success_response(ann.to_dict(), "Announcement published", 201)


@operations_bp.route("/announcements/<int:ann_id>", methods=["DELETE"])
@require_roles("faculty", "admin")
def delete_announcement(ann_id: int):
    ann = db.session.get(Announcement, ann_id)
    if not ann:
        return error_response("Announcement not found", 404)
    user = get_current_user()
    if user.role == "faculty" and ann.author_user_id != user.id:
        return error_response("You can only delete your own announcements", 403)
    db.session.delete(ann)
    db.session.commit()
    return success_response(None, "Announcement deleted")


# ---------- Notifications ----------
@operations_bp.route("/notifications", methods=["GET"])
@require_roles()
def list_notifications():
    user = get_current_user()
    unread_only = request.args.get("unread") == "true"
    query = Notification.query.filter_by(user_id=user.id)
    if unread_only:
        query = query.filter_by(is_read=False)
    items, meta = paginate_query(query.order_by(Notification.created_at.desc()), default_per_page=25)
    unread_count = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    meta["unread_count"] = unread_count
    return success_response(items, "Notifications fetched", meta=meta)


@operations_bp.route("/notifications/<int:note_id>/read", methods=["PUT"])
@require_roles()
def mark_notification_read(note_id: int):
    user = get_current_user()
    note = Notification.query.filter_by(id=note_id, user_id=user.id).first()
    if not note:
        return error_response("Notification not found", 404)
    note.is_read = True
    db.session.commit()
    return success_response(note.to_dict(), "Notification marked as read")


@operations_bp.route("/notifications/read-all", methods=["PUT"])
@require_roles()
def mark_all_notifications_read():
    user = get_current_user()
    Notification.query.filter_by(user_id=user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return success_response(None, "All notifications marked as read")


# ---------- Student-Faculty Communication ----------
@operations_bp.route("/messages", methods=["GET"])
@require_roles()
def list_messages():
    user = get_current_user()
    msgs = (
        CommunicationMessage.query.filter(
            (CommunicationMessage.sender_user_id == user.id) | (CommunicationMessage.recipient_user_id == user.id)
        )
        .order_by(CommunicationMessage.created_at.desc())
        .limit(50)
        .all()
    )
    contacts_q = User.query.filter(User.id != user.id, User.is_active.is_(True), User.is_approved.is_(True))
    if user.role == "student":
        contacts_q = contacts_q.filter(User.role.in_(["faculty", "admin"]))
    contacts = [{"id": u.id, "full_name": u.full_name, "role": u.role, "email": u.email} for u in contacts_q.all()]
    return success_response({"messages": [m.to_dict() for m in msgs], "contacts": contacts}, "Messages fetched")


@operations_bp.route("/messages", methods=["POST"])
@require_roles()
def send_message():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    recipient_id = data.get("recipient_user_id")
    subject_line = (data.get("subject_line") or "").strip()
    body = (data.get("body") or "").strip()
    if not recipient_id or not subject_line or not body:
        return error_response("recipient_user_id, subject_line, and body are required", 400)
    recipient = db.session.get(User, recipient_id)
    if not recipient:
        return error_response("Recipient user not found", 404)

    msg = CommunicationMessage(
        sender_user_id=user.id,
        recipient_user_id=recipient.id,
        subject_line=subject_line,
        body=body,
    )
    db.session.add(msg)
    create_notification(
        recipient.id,
        f"New Message from {user.full_name}",
        subject_line,
        notification_type="message",
        link=f"/{recipient.role}/messages",
    )
    db.session.commit()
    return success_response(msg.to_dict(), "Message sent", 201)
