from flask import Blueprint, request
from marshmallow import ValidationError

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Enrollment, Subject
from app.models.assessment import Assignment, Submission
from app.models.base import utc_now
from app.schemas.academic_schema import AssignmentSchema
from app.services.notification_service import create_notification
from app.utils.responses import error_response, paginate_query, success_response
from app.utils.validators import parse_iso_datetime, save_uploaded_file

assignments_bp = Blueprint("assignments", __name__, url_prefix="/api/v1/assignments")


@assignments_bp.route("", methods=["GET"])
@require_roles()
def list_assignments():
    """List assignments filtered by role, subject, or search query."""
    user = get_current_user()
    subject_id = request.args.get("subject_id", type=int)
    search = (request.args.get("search") or "").strip()

    query = Assignment.query
    if user.role == "student" and user.student_profile:
        enrolled_ids = [e.subject_id for e in user.student_profile.enrollments]
        if enrolled_ids:
            query = query.filter(Assignment.subject_id.in_(enrolled_ids))
    elif user.role == "faculty" and user.faculty_profile:
        subject_ids = [s.id for s in user.faculty_profile.subjects]
        if subject_ids:
            query = query.filter(Assignment.subject_id.in_(subject_ids))

    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if search:
        query = query.filter(Assignment.title.ilike(f"%{search}%"))

    items, meta = paginate_query(query.order_by(Assignment.due_date.asc()))

    # Attach current student's submission status if student
    if user.role == "student" and user.student_profile:
        sub_map = {
            s.assignment_id: s.to_dict()
            for s in Submission.query.filter_by(student_id=user.student_profile.id).all()
        }
        for item in items:
            item["my_submission"] = sub_map.get(item["id"])

    return success_response(items, "Assignments fetched", meta=meta)


@assignments_bp.route("", methods=["POST"])
@require_roles("faculty", "admin")
def create_assignment():
    """Create a new assignment and notify enrolled students."""
    user = get_current_user()
    raw = request.get_json(silent=True) or {}
    try:
        payload = AssignmentSchema().load(raw)
        due_dt = parse_iso_datetime(payload["due_date"])
    except (ValidationError, ValueError) as err:
        details = err.messages if isinstance(err, ValidationError) else {"due_date": ["Invalid ISO datetime"]}
        return error_response("Validation failed", 400, details)

    subject = db.session.get(Subject, payload["subject_id"])
    if not subject:
        return error_response("Subject not found", 404)
    if user.role == "faculty" and user.faculty_profile and subject.faculty_id != user.faculty_profile.id:
        return error_response("You can only create assignments for your assigned subjects", 403)

    assignment = Assignment(
        subject_id=subject.id,
        faculty_id=user.faculty_profile.id if user.faculty_profile else subject.faculty_id,
        title=payload["title"].strip(),
        description=payload["description"].strip(),
        due_date=due_dt,
        max_marks=payload["max_marks"],
    )
    db.session.add(assignment)
    db.session.flush()

    enrollments = Enrollment.query.filter_by(subject_id=subject.id).all()
    for enr in enrollments:
        if enr.student and enr.student.user_id:
            create_notification(
                enr.student.user_id,
                "New Assignment Posted",
                f"{subject.code}: {assignment.title} (Due {due_dt.strftime('%Y-%m-%d')})",
                notification_type="assignment",
                link="/student/assignments",
            )

    record_audit_log(user.id, "ASSIGNMENT_CREATED", "Assignment", assignment.id)
    db.session.commit()
    return success_response(assignment.to_dict(), "Assignment created", 201)


@assignments_bp.route("/<int:assignment_id>/submit", methods=["POST"])
@require_roles("student")
def submit_assignment(assignment_id: int):
    """Submit or update a student's assignment submission."""
    user = get_current_user()
    if not user.student_profile:
        return error_response("Student profile not found", 404)
    assignment = db.session.get(Assignment, assignment_id)
    if not assignment:
        return error_response("Assignment not found", 404)

    file_url = None
    if "file" in request.files and request.files["file"].filename:
        try:
            file_url, _ = save_uploaded_file(request.files["file"], subfolder="submissions")
        except ValueError as exc:
            return error_response(str(exc), 400)

    json_body = request.get_json(silent=True) or {}
    submission_text = request.form.get("submission_text") or json_body.get("submission_text")
    if not file_url:
        file_url = json_body.get("file_url")

    if not submission_text and not file_url:
        return error_response("Provide submission text or upload a file", 400)

    now = utc_now()
    status = "late" if assignment.due_date and now > assignment.due_date else "submitted"
    sub = Submission.query.filter_by(assignment_id=assignment.id, student_id=user.student_profile.id).first()
    if sub:
        sub.submission_text = submission_text
        if file_url:
            sub.file_url = file_url
        sub.submitted_at = now
        sub.status = status
    else:
        sub = Submission(
            assignment_id=assignment.id,
            student_id=user.student_profile.id,
            submission_text=submission_text,
            file_url=file_url,
            submitted_at=now,
            status=status,
        )
        db.session.add(sub)

    if assignment.faculty and assignment.faculty.user_id:
        create_notification(
            assignment.faculty.user_id,
            "Assignment Submission Received",
            f"{user.full_name} submitted '{assignment.title}'.",
            notification_type="assignment",
            link="/faculty/assignments",
        )

    record_audit_log(user.id, "ASSIGNMENT_SUBMITTED", "Submission", assignment.id)
    db.session.commit()
    return success_response(sub.to_dict(), "Assignment submitted successfully", 201)


@assignments_bp.route("/<int:assignment_id>/submissions", methods=["GET"])
@require_roles("faculty", "admin")
def list_submissions(assignment_id: int):
    """List all student submissions for an assignment."""
    assignment = db.session.get(Assignment, assignment_id)
    if not assignment:
        return error_response("Assignment not found", 404)
    subs = [s.to_dict() for s in Submission.query.filter_by(assignment_id=assignment_id).order_by(Submission.submitted_at.desc()).all()]
    return success_response(subs, "Submissions fetched")


@assignments_bp.route("/submissions/<int:submission_id>/grade", methods=["PUT"])
@require_roles("faculty", "admin")
def grade_submission(submission_id: int):
    """Evaluate and grade a student submission."""
    sub = db.session.get(Submission, submission_id)
    if not sub:
        return error_response("Submission not found", 404)
    data = request.get_json(silent=True) or {}
    marks = data.get("marks_obtained")
    if marks is None:
        return error_response("marks_obtained is required", 400)
    try:
        marks_val = float(marks)
    except (TypeError, ValueError):
        return error_response("marks_obtained must be a number", 400)

    max_m = sub.assignment.max_marks if sub.assignment else 100.0
    if marks_val < 0 or marks_val > max_m:
        return error_response(f"marks_obtained must be between 0 and {max_m}", 400)

    sub.marks_obtained = marks_val
    sub.feedback = data.get("feedback", "")
    sub.status = "graded"

    if sub.student and sub.student.user_id:
        create_notification(
            sub.student.user_id,
            "Assignment Graded",
            f"Your submission for '{sub.assignment.title}' scored {marks_val}/{max_m}.",
            notification_type="grade",
            link="/student/assignments",
        )

    record_audit_log(get_current_user().id, "SUBMISSION_GRADED", "Submission", sub.id, {"marks": marks_val})
    db.session.commit()
    return success_response(sub.to_dict(), "Submission graded successfully")
