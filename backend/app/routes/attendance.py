from collections import defaultdict

from flask import Blueprint, request
from marshmallow import ValidationError

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Enrollment, Subject
from app.models.assessment import Attendance
from app.models.user import Student
from app.schemas.academic_schema import AttendanceBatchSchema
from app.services.notification_service import create_notification
from app.utils.responses import error_response, paginate_query, success_response

attendance_bp = Blueprint("attendance", __name__, url_prefix="/api/v1/attendance")


@attendance_bp.route("", methods=["GET"])
@require_roles()
def list_attendance():
    """List attendance records filtered by role, subject, student, and date range."""
    user = get_current_user()
    query = Attendance.query

    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        query = query.filter_by(student_id=user.student_profile.id)
    elif user.role == "faculty" and user.faculty_profile:
        subject_ids = [s.id for s in user.faculty_profile.subjects]
        if subject_ids and not request.args.get("subject_id"):
            query = query.filter(Attendance.subject_id.in_(subject_ids))

    subject_id = request.args.get("subject_id", type=int)
    student_id = request.args.get("student_id", type=int)
    status = request.args.get("status")
    date_str = request.args.get("date")

    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if student_id and user.role in ("faculty", "admin"):
        query = query.filter_by(student_id=student_id)
    if status:
        query = query.filter_by(status=status)
    if date_str:
        query = query.filter(Attendance.date == date_str)

    items, meta = paginate_query(query.order_by(Attendance.date.desc(), Attendance.id.desc()))
    return success_response(items, "Attendance records fetched", meta=meta)


@attendance_bp.route("/summary", methods=["GET"])
@require_roles("student", "faculty", "admin")
def attendance_summary():
    """Return subject-wise attendance summary and overall attendance percentage."""
    user = get_current_user()
    student_id = request.args.get("student_id", type=int)
    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        student_id = user.student_profile.id

    query = Attendance.query
    if student_id:
        query = query.filter_by(student_id=student_id)
    elif user.role == "faculty" and user.faculty_profile:
        subject_ids = [s.id for s in user.faculty_profile.subjects]
        query = query.filter(Attendance.subject_id.in_(subject_ids)) if subject_ids else query.filter(Attendance.id == -1)

    records = query.all()
    by_subject = defaultdict(lambda: {"subject_id": None, "subject_code": "", "subject_name": "", "total": 0, "present": 0, "late": 0, "absent": 0, "excused": 0})

    total_classes = 0
    attended_classes = 0
    for rec in records:
        total_classes += 1
        if rec.status in ("present", "late", "excused"):
            attended_classes += 1
        bucket = by_subject[rec.subject_id]
        bucket["subject_id"] = rec.subject_id
        bucket["subject_code"] = rec.subject.code if rec.subject else ""
        bucket["subject_name"] = rec.subject.name if rec.subject else ""
        bucket["total"] += 1
        bucket[rec.status] += 1

    subjects_summary = []
    for bucket in by_subject.values():
        attended = bucket["present"] + bucket["late"] + bucket["excused"]
        pct = round((attended / bucket["total"]) * 100, 1) if bucket["total"] > 0 else 0.0
        bucket["percentage"] = pct
        subjects_summary.append(bucket)

    overall_pct = round((attended_classes / total_classes) * 100, 1) if total_classes > 0 else 0.0
    return success_response(
        {
            "overall_percentage": overall_pct,
            "total_classes": total_classes,
            "attended_classes": attended_classes,
            "subject_breakdown": sorted(subjects_summary, key=lambda x: x["subject_code"]),
        },
        "Attendance summary computed",
    )


@attendance_bp.route("/mark", methods=["POST"])
@require_roles("faculty", "admin")
def mark_attendance_batch():
    """Batch mark or update attendance for a subject on a date, recording audit trails on edits."""
    try:
        payload = AttendanceBatchSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    user = get_current_user()
    subject = db.session.get(Subject, payload["subject_id"])
    if not subject:
        return error_response("Subject not found", 404)
    if user.role == "faculty" and user.faculty_profile and subject.faculty_id != user.faculty_profile.id:
        return error_response("You can only mark attendance for your assigned subjects", 403)

    target_date = payload["date"]
    saved_records = []
    for item in payload["records"]:
        sid = item.get("student_id")
        status = item.get("status")
        remarks = item.get("remarks")
        if status not in ("present", "absent", "late", "excused"):
            return error_response(f"Invalid attendance status '{status}'", 400)
        student = db.session.get(Student, sid)
        if not student:
            continue

        existing = Attendance.query.filter_by(student_id=sid, subject_id=subject.id, date=target_date).first()
        if existing:
            old_status = existing.status
            if old_status != status or existing.remarks != remarks:
                existing.status = status
                existing.remarks = remarks
                existing.marked_by_user_id = user.id
                record_audit_log(
                    user.id,
                    "ATTENDANCE_EDITED",
                    "Attendance",
                    existing.id,
                    {
                        "student_id": sid,
                        "subject_id": subject.id,
                        "date": target_date.isoformat(),
                        "old_status": old_status,
                        "new_status": status,
                        "remarks": remarks,
                    },
                )
            saved_records.append(existing)
        else:
            rec = Attendance(
                student_id=sid,
                subject_id=subject.id,
                date=target_date,
                status=status,
                marked_by_user_id=user.id,
                remarks=remarks,
            )
            db.session.add(rec)
            db.session.flush()
            saved_records.append(rec)
            if status == "absent" and student.user_id:
                create_notification(
                    student.user_id,
                    "Attendance Alert",
                    f"You were marked absent for {subject.code} ({subject.name}) on {target_date.isoformat()}.",
                    notification_type="attendance",
                    link="/student/attendance",
                )

    record_audit_log(
        user.id,
        "ATTENDANCE_BATCH_MARKED",
        "Subject",
        subject.id,
        {"date": target_date.isoformat(), "count": len(saved_records)},
    )
    db.session.commit()
    return success_response([r.to_dict() for r in saved_records], "Attendance recorded successfully", 201)


@attendance_bp.route("/<int:attendance_id>", methods=["PUT"])
@require_roles("faculty", "admin")
def update_single_attendance(attendance_id: int):
    """Edit an individual attendance record with explicit audit logging."""
    rec = db.session.get(Attendance, attendance_id)
    if not rec:
        return error_response("Attendance record not found", 404)
    user = get_current_user()
    if user.role == "faculty" and user.faculty_profile and rec.subject.faculty_id != user.faculty_profile.id:
        return error_response("You can only edit attendance for your assigned subjects", 403)

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in ("present", "absent", "late", "excused"):
        return error_response("Status must be present, absent, late, or excused", 400)

    old_status = rec.status
    rec.status = new_status
    rec.remarks = data.get("remarks", rec.remarks)
    rec.marked_by_user_id = user.id

    record_audit_log(
        user.id,
        "ATTENDANCE_EDITED",
        "Attendance",
        rec.id,
        {
            "student_id": rec.student_id,
            "subject_id": rec.subject_id,
            "date": rec.date.isoformat(),
            "old_status": old_status,
            "new_status": new_status,
            "remarks": rec.remarks,
        },
    )
    db.session.commit()
    return success_response(rec.to_dict(), "Attendance updated with audit trail")


@attendance_bp.route("/roster/<int:subject_id>", methods=["GET"])
@require_roles("faculty", "admin")
def subject_roster(subject_id: int):
    """Return enrolled students for a subject along with existing attendance for a given date."""
    subject = db.session.get(Subject, subject_id)
    if not subject:
        return error_response("Subject not found", 404)
    target_date = request.args.get("date")

    enrollments = Enrollment.query.filter_by(subject_id=subject_id).all()
    if enrollments:
        students = [e.student for e in enrollments if e.student]
    else:
        students = Student.query.filter_by(course_id=subject.course_id, semester=subject.semester).all()

    existing_map = {}
    if target_date:
        recs = Attendance.query.filter_by(subject_id=subject_id, date=target_date).all()
        existing_map = {r.student_id: r for r in recs}

    roster = []
    for stu in students:
        existing = existing_map.get(stu.id)
        roster.append(
            {
                "student_id": stu.id,
                "student_code": stu.student_code,
                "full_name": stu.user.full_name if stu.user else "",
                "semester": stu.semester,
                "section": stu.section,
                "status": existing.status if existing else "present",
                "remarks": existing.remarks if existing else "",
                "attendance_id": existing.id if existing else None,
            }
        )

    return success_response(roster, "Subject roster fetched")
