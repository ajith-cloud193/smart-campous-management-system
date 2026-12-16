from flask import Blueprint, request
from marshmallow import ValidationError

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Subject
from app.models.assessment import Examination, Mark, Result
from app.models.user import Student
from app.schemas.academic_schema import ExaminationSchema, MarkEntrySchema
from app.services.gpa_service import compute_grade, recalculate_student_gpa
from app.services.notification_service import create_notification
from app.utils.responses import error_response, paginate_query, success_response

exams_bp = Blueprint("examinations", __name__, url_prefix="/api/v1")


# ---------- Examination Schedule ----------
@exams_bp.route("/examinations", methods=["GET"])
@require_roles()
def list_examinations():
    user = get_current_user()
    semester = request.args.get("semester", type=int)
    subject_id = request.args.get("subject_id", type=int)
    query = Examination.query
    if user.role == "student" and user.student_profile:
        enrolled_ids = [e.subject_id for e in user.student_profile.enrollments]
        if enrolled_ids:
            query = query.filter(Examination.subject_id.in_(enrolled_ids))
    if semester:
        query = query.filter_by(semester=semester)
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    items, meta = paginate_query(query.order_by(Examination.exam_date.asc()))
    return success_response(items, "Examination schedule fetched", meta=meta)


@exams_bp.route("/examinations", methods=["POST"])
@require_roles("admin", "faculty")
def create_examination():
    try:
        payload = ExaminationSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    subject = db.session.get(Subject, payload["subject_id"])
    if not subject:
        return error_response("Subject not found", 404)

    exam = Examination(**payload)
    db.session.add(exam)
    db.session.flush()
    record_audit_log(get_current_user().id, "EXAMINATION_CREATED", "Examination", exam.id)
    db.session.commit()
    return success_response(exam.to_dict(), "Examination scheduled", 201)


@exams_bp.route("/examinations/<int:exam_id>", methods=["DELETE"])
@require_roles("admin")
def delete_examination(exam_id: int):
    exam = db.session.get(Examination, exam_id)
    if not exam:
        return error_response("Examination not found", 404)
    db.session.delete(exam)
    record_audit_log(get_current_user().id, "EXAMINATION_DELETED", "Examination", exam_id)
    db.session.commit()
    return success_response(None, "Examination deleted")


# ---------- Marks Entry & Viewing ----------
@exams_bp.route("/marks", methods=["GET"])
@require_roles()
def list_marks():
    user = get_current_user()
    query = Mark.query
    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        query = query.filter_by(student_id=user.student_profile.id)
    elif user.role == "faculty" and user.faculty_profile:
        subject_ids = [s.id for s in user.faculty_profile.subjects]
        if subject_ids and not request.args.get("subject_id"):
            query = query.filter(Mark.subject_id.in_(subject_ids))

    student_id = request.args.get("student_id", type=int)
    subject_id = request.args.get("subject_id", type=int)
    semester = request.args.get("semester", type=int)
    if student_id and user.role in ("faculty", "admin"):
        query = query.filter_by(student_id=student_id)
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if semester:
        query = query.filter_by(semester=semester)

    items, meta = paginate_query(query.order_by(Mark.semester.desc(), Mark.id.desc()))
    return success_response(items, "Marks fetched", meta=meta)


@exams_bp.route("/marks", methods=["POST"])
@require_roles("faculty", "admin")
def enter_marks():
    """Enter or update student internal/external marks and auto-recalculate GPA."""
    try:
        payload = MarkEntrySchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    user = get_current_user()
    student = db.session.get(Student, payload["student_id"])
    subject = db.session.get(Subject, payload["subject_id"])
    if not student or not subject:
        return error_response("Student or Subject not found", 404)
    if user.role == "faculty" and user.faculty_profile and subject.faculty_id != user.faculty_profile.id:
        return error_response("You can only enter marks for your assigned subjects", 403)

    total = round(payload["internal_marks"] + payload["external_marks"], 2)
    max_m = payload["max_marks"]
    if total > max_m:
        return error_response(f"Total marks ({total}) cannot exceed max marks ({max_m})", 400)

    pct = (total / max_m) * 100.0 if max_m > 0 else 0.0
    grade, grade_points = compute_grade(pct)

    mark = Mark.query.filter_by(
        student_id=student.id,
        subject_id=subject.id,
        semester=payload["semester"],
    ).first()
    if not mark:
        mark = Mark(student_id=student.id, subject_id=subject.id, semester=payload["semester"])
        db.session.add(mark)

    mark.examination_id = payload.get("examination_id")
    mark.internal_marks = payload["internal_marks"]
    mark.external_marks = payload["external_marks"]
    mark.total_marks = total
    mark.max_marks = max_m
    mark.grade = grade
    mark.grade_points = grade_points
    mark.entered_by_user_id = user.id

    db.session.flush()
    recalculate_student_gpa(student.id, semester=payload["semester"], publish=False)
    record_audit_log(
        user.id,
        "MARKS_ENTERED",
        "Mark",
        mark.id,
        {"student_id": student.id, "subject_id": subject.id, "total": total, "grade": grade},
    )
    db.session.commit()
    return success_response(mark.to_dict(), "Marks saved and GPA recalculated", 201)


# ---------- Results & Publishing ----------
@exams_bp.route("/results", methods=["GET"])
@require_roles()
def list_results():
    user = get_current_user()
    query = Result.query
    if user.role == "student":
        if not user.student_profile:
            return error_response("Student profile not found", 404)
        query = query.filter_by(student_id=user.student_profile.id, is_published=True)
    semester = request.args.get("semester", type=int)
    if semester:
        query = query.filter_by(semester=semester)
    results = [r.to_dict() for r in query.order_by(Result.semester.desc()).all()]
    return success_response(results, "Results fetched")


@exams_bp.route("/results/publish", methods=["POST"])
@require_roles("faculty", "admin")
def publish_results():
    """Publish semester results for a semester or specific student and notify students."""
    data = request.get_json(silent=True) or {}
    try:
        semester = int(data.get("semester", 1))
    except (TypeError, ValueError):
        return error_response("Valid semester integer is required", 400)
    student_id = data.get("student_id")

    query = Student.query
    if student_id:
        query = query.filter_by(id=student_id)

    published_results = []
    for stu in query.all():
        res = recalculate_student_gpa(stu.id, semester=semester, publish=True)
        if res:
            published_results.append(res)
            if stu.user_id:
                create_notification(
                    stu.user_id,
                    "Semester Results Published",
                    f"Semester {semester} results published. SGPA: {res.sgpa}, CGPA: {res.cgpa}.",
                    notification_type="result",
                    link="/student/results",
                )

    record_audit_log(
        get_current_user().id,
        "RESULTS_PUBLISHED",
        "Result",
        semester,
        {"count": len(published_results)},
    )
    db.session.commit()
    return success_response([r.to_dict() for r in published_results], "Results published successfully")
