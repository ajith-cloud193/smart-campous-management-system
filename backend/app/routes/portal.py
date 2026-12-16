import os

from flask import Blueprint, current_app, jsonify, request, send_file, send_from_directory

from app.extensions import db
from app.middleware.auth import get_current_user, require_roles
from app.models.academic import Course, Department, Subject, Timetable
from app.models.assessment import Assignment, Attendance, Examination, Mark, Result, Submission
from app.models.operations import Announcement, Fee, LeaveRequest, Notification
from app.models.user import Student
from app.services.report_service import generate_excel_report, generate_pdf_report
from app.utils.responses import error_response, success_response

portal_bp = Blueprint("portal", __name__, url_prefix="/api/v1")


@portal_bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for Docker and monitoring probes."""
    try:
        db.session.execute(db.text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    status_code = 200 if db_ok else 503
    return jsonify({"status": "healthy" if db_ok else "degraded", "database": db_ok}), status_code


@portal_bp.route("/student/dashboard", methods=["GET"])
@require_roles("student")
def student_dashboard():
    """Aggregate real database-backed analytics and widgets for the Student Portal."""
    user = get_current_user()
    stu = user.student_profile
    if not stu:
        return error_response("Student profile not found", 404)

    attendance_records = Attendance.query.filter_by(student_id=stu.id).all()
    total_classes = len(attendance_records)
    present_count = sum(1 for a in attendance_records if a.status in ("present", "late", "excused"))
    attendance_pct = round((present_count / total_classes) * 100, 1) if total_classes > 0 else 0.0

    enrolled_subject_ids = [e.subject_id for e in stu.enrollments]
    assignments = (
        Assignment.query.filter(Assignment.subject_id.in_(enrolled_subject_ids)).order_by(Assignment.due_date.asc()).all()
        if enrolled_subject_ids
        else []
    )
    submitted_ids = {s.assignment_id for s in Submission.query.filter_by(student_id=stu.id).all()}
    pending_assignments = [a.to_dict() for a in assignments if a.id not in submitted_ids]

    fees = Fee.query.filter_by(student_id=stu.id).all()
    pending_fee_balance = round(sum(max(0.0, f.amount - f.paid_amount) for f in fees), 2)

    results = [r.to_dict() for r in Result.query.filter_by(student_id=stu.id, is_published=True).order_by(Result.semester.asc()).all()]
    marks = [m.to_dict() for m in Mark.query.filter_by(student_id=stu.id).all()]
    upcoming_exams = (
        [e.to_dict() for e in Examination.query.filter(Examination.subject_id.in_(enrolled_subject_ids)).order_by(Examination.exam_date.asc()).limit(5).all()]
        if enrolled_subject_ids
        else []
    )
    notices = [
        a.to_dict()
        for a in Announcement.query.filter(Announcement.target_role.in_(["all", "student"]))
        .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
        .limit(5)
        .all()
    ]
    timetable = (
        [t.to_dict() for t in Timetable.query.filter(Timetable.subject_id.in_(enrolled_subject_ids)).order_by(Timetable.day_of_week, Timetable.start_time).all()]
        if enrolled_subject_ids
        else []
    )
    unread_notifications = Notification.query.filter_by(user_id=user.id, is_read=False).count()

    return success_response(
        {
            "student": stu.to_dict(),
            "kpis": {
                "cgpa": round(stu.cgpa, 2),
                "attendance_percentage": attendance_pct,
                "total_classes": total_classes,
                "enrolled_subjects": len(enrolled_subject_ids),
                "pending_assignments": len(pending_assignments),
                "pending_fee_balance": pending_fee_balance,
                "unread_notifications": unread_notifications,
            },
            "pending_assignments_list": pending_assignments[:5],
            "results_trend": results,
            "marks_summary": marks,
            "upcoming_exams": upcoming_exams,
            "notices": notices,
            "timetable": timetable,
        },
        "Student dashboard loaded",
    )


@portal_bp.route("/faculty/dashboard", methods=["GET"])
@require_roles("faculty")
def faculty_dashboard():
    """Aggregate real database-backed analytics and workload for the Faculty Portal."""
    user = get_current_user()
    fac = user.faculty_profile
    if not fac:
        return error_response("Faculty profile not found", 404)

    subjects = Subject.query.filter_by(faculty_id=fac.id).all()
    subject_ids = [s.id for s in subjects]

    total_students = sum(len(s.enrollments) for s in subjects)
    assignments = Assignment.query.filter(Assignment.subject_id.in_(subject_ids)).all() if subject_ids else []
    assignment_ids = [a.id for a in assignments]
    ungraded_submissions = (
        Submission.query.filter(Submission.assignment_id.in_(assignment_ids), Submission.status != "graded").count()
        if assignment_ids
        else 0
    )
    pending_leaves = LeaveRequest.query.filter_by(status="pending").count()
    timetable = [t.to_dict() for t in Timetable.query.filter_by(faculty_id=fac.id).order_by(Timetable.day_of_week, Timetable.start_time).all()]

    subject_performance = []
    for subj in subjects:
        subj_att = Attendance.query.filter_by(subject_id=subj.id).all()
        att_rate = (
            round(sum(1 for a in subj_att if a.status in ("present", "late", "excused")) / len(subj_att) * 100, 1)
            if subj_att
            else 0.0
        )
        subj_marks = Mark.query.filter_by(subject_id=subj.id).all()
        avg_score = round(sum(m.total_marks for m in subj_marks) / len(subj_marks), 1) if subj_marks else 0.0
        subject_performance.append(
            {
                "subject_code": subj.code,
                "subject_name": subj.name,
                "enrolled": len(subj.enrollments),
                "attendance_rate": att_rate,
                "average_marks": avg_score,
            }
        )

    notices = [
        a.to_dict()
        for a in Announcement.query.filter(Announcement.target_role.in_(["all", "faculty"]))
        .order_by(Announcement.is_pinned.desc(), Announcement.created_at.desc())
        .limit(5)
        .all()
    ]

    return success_response(
        {
            "faculty": fac.to_dict(),
            "kpis": {
                "assigned_subjects": len(subjects),
                "total_students": total_students,
                "active_assignments": len(assignments),
                "ungraded_submissions": ungraded_submissions,
                "pending_leaves": pending_leaves,
                "unread_notifications": Notification.query.filter_by(user_id=user.id, is_read=False).count(),
            },
            "subjects": [s.to_dict() for s in subjects],
            "subject_performance": subject_performance,
            "timetable": timetable,
            "notices": notices,
        },
        "Faculty dashboard loaded",
    )


@portal_bp.route("/search", methods=["GET"])
@require_roles()
def global_search():
    """Global search across departments, courses, subjects, announcements, and (for staff) students."""
    q = (request.args.get("q") or "").strip()
    if len(q) < 2:
        return success_response({"results": []}, "Enter at least 2 characters")

    user = get_current_user()
    like = f"%{q}%"
    results = []

    for d in Department.query.filter((Department.name.ilike(like)) | (Department.code.ilike(like))).limit(5).all():
        results.append({"type": "Department", "title": f"{d.code} — {d.name}", "subtitle": d.building or "Campus"})
    for c in Course.query.filter((Course.name.ilike(like)) | (Course.code.ilike(like))).limit(5).all():
        results.append({"type": "Course", "title": f"{c.code} — {c.name}", "subtitle": f"{c.duration_semesters} semesters"})
    for s in Subject.query.filter((Subject.name.ilike(like)) | (Subject.code.ilike(like))).limit(6).all():
        results.append({"type": "Subject", "title": f"{s.code} — {s.name}", "subtitle": f"Semester {s.semester}"})
    for a in Announcement.query.filter(Announcement.title.ilike(like)).limit(5).all():
        results.append({"type": "Announcement", "title": a.title, "subtitle": a.category})

    if user.role in ("admin", "faculty"):
        for stu in Student.query.filter(Student.student_code.ilike(like)).limit(5).all():
            results.append(
                {
                    "type": "Student",
                    "title": f"{stu.student_code} — {stu.user.full_name if stu.user else ''}",
                    "subtitle": f"Semester {stu.semester}",
                }
            )

    return success_response({"results": results}, "Search completed")


@portal_bp.route("/files/<path:subfolder>/<path:filename>", methods=["GET"])
def serve_uploaded_file(subfolder: str, filename: str):
    """Serve safely stored uploaded files."""
    upload_root = current_app.config["UPLOAD_FOLDER"]
    target_dir = os.path.join(upload_root, subfolder)
    if not os.path.exists(os.path.join(target_dir, filename)):
        return error_response("File not found", 404)
    return send_from_directory(target_dir, filename)


# ---------- PDF & Excel Reports ----------
@portal_bp.route("/reports/academic/pdf", methods=["GET"])
@require_roles()
def export_academic_pdf():
    """Download student academic transcript & marks report as PDF."""
    user = get_current_user()
    student_id = request.args.get("student_id", type=int)
    stu = user.student_profile if user.role == "student" else db.session.get(Student, student_id)
    if not stu:
        stu = Student.query.first()
    if not stu:
        return error_response("No student found for report", 404)

    marks = Mark.query.filter_by(student_id=stu.id).order_by(Mark.semester, Mark.id).all()
    rows = [
        [
            m.subject.code if m.subject else "-",
            m.subject.name if m.subject else "-",
            str(m.semester),
            f"{m.internal_marks}/{m.external_marks}",
            f"{m.total_marks}/{m.max_marks}",
            m.grade,
        ]
        for m in marks
    ] or [["-", "No marks recorded yet", "-", "-", "-", "-"]]

    pdf_buf = generate_pdf_report(
        "Smart Campus Official Academic Report",
        f"Student: {stu.user.full_name if stu.user else ''} ({stu.student_code}) | CGPA: {stu.cgpa:.2f}",
        ["Code", "Subject", "Sem", "Int / Ext", "Total", "Grade"],
        rows,
    )
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"academic_report_{stu.student_code}.pdf",
    )


@portal_bp.route("/reports/attendance/excel", methods=["GET"])
@require_roles()
def export_attendance_excel():
    """Download attendance report as an Excel (.xlsx) workbook."""
    user = get_current_user()
    query = Attendance.query
    if user.role == "student" and user.student_profile:
        query = query.filter_by(student_id=user.student_profile.id)
    elif request.args.get("subject_id", type=int):
        query = query.filter_by(subject_id=request.args.get("subject_id", type=int))

    records = query.order_by(Attendance.date.desc()).limit(500).all()
    rows = [
        [
            r.date.isoformat() if r.date else "",
            r.student.student_code if r.student else "",
            r.student.user.full_name if r.student and r.student.user else "",
            r.subject.code if r.subject else "",
            r.subject.name if r.subject else "",
            r.status.upper(),
            r.remarks or "",
        ]
        for r in records
    ]
    xlsx_buf = generate_excel_report(
        "Attendance Report",
        ["Date", "Student ID", "Student Name", "Subject Code", "Subject Name", "Status", "Remarks"],
        rows,
    )
    return send_file(
        xlsx_buf,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="smart_campus_attendance_report.xlsx",
    )


@portal_bp.route("/reports/fees/pdf", methods=["GET"])
@require_roles()
def export_fees_pdf():
    """Download fee statement as PDF."""
    user = get_current_user()
    query = Fee.query
    if user.role == "student" and user.student_profile:
        query = query.filter_by(student_id=user.student_profile.id)
    fees = query.order_by(Fee.due_date.asc()).all()
    rows = [
        [
            f.student.student_code if f.student else "-",
            f.title,
            f"Sem {f.semester}",
            f"${f.amount:.2f}",
            f"${f.paid_amount:.2f}",
            f.status.upper(),
        ]
        for f in fees
    ] or [["-", "No fee records", "-", "$0.00", "$0.00", "-"]]

    pdf_buf = generate_pdf_report(
        "Smart Campus Fee Collection Statement",
        f"Generated for {user.full_name} ({user.role.title()})",
        ["Student ID", "Title", "Semester", "Amount", "Paid", "Status"],
        rows,
    )
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="smart_campus_fee_statement.pdf",
    )


# ---------- OpenAPI 3.0 & Swagger UI ----------
@portal_bp.route("/openapi.json", methods=["GET"])
def openapi_spec():
    """Return dynamic OpenAPI 3.0 specification covering all Smart Campus REST APIs."""
    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Smart Campus Management System API",
            "version": "1.0.0",
            "description": "Production RESTful API for Student, Faculty, and Administrator Portals with JWT RBAC.",
        },
        "servers": [{"url": "/api/v1"}],
        "components": {
            "securitySchemes": {
                "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
            }
        },
        "security": [{"bearerAuth": []}],
        "paths": {
            "/health": {"get": {"summary": "Health check", "security": []}},
            "/catalog": {"get": {"summary": "Public department & course catalog", "security": []}},
            "/auth/register": {"post": {"summary": "Register student or faculty", "security": []}},
            "/auth/login": {"post": {"summary": "Authenticate and get JWT tokens", "security": []}},
            "/auth/refresh": {"post": {"summary": "Refresh access token"}},
            "/auth/verify-email": {"post": {"summary": "Verify email address", "security": []}},
            "/auth/forgot-password": {"post": {"summary": "Request password reset", "security": []}},
            "/auth/reset-password": {"post": {"summary": "Reset password with token", "security": []}},
            "/auth/change-password": {"post": {"summary": "Change password"}},
            "/auth/me": {"get": {"summary": "Get profile"}, "put": {"summary": "Update profile"}},
            "/auth/avatar": {"post": {"summary": "Upload avatar photo"}},
            "/student/dashboard": {"get": {"summary": "Student portal dashboard analytics"}},
            "/faculty/dashboard": {"get": {"summary": "Faculty portal dashboard analytics"}},
            "/admin/dashboard": {"get": {"summary": "Administrator portal analytics"}},
            "/admin/users": {"get": {"summary": "List & filter users"}},
            "/admin/users/{id}/approve": {"put": {"summary": "Approve or hold account"}},
            "/admin/users/{id}/status": {"put": {"summary": "Activate/deactivate or update role"}},
            "/admin/audit-logs": {"get": {"summary": "View audit logs"}},
            "/admin/settings": {"get": {"summary": "Get system settings"}, "put": {"summary": "Update settings"}},
            "/departments": {"get": {"summary": "List departments"}, "post": {"summary": "Create department"}},
            "/courses": {"get": {"summary": "List courses"}, "post": {"summary": "Create course"}},
            "/subjects": {"get": {"summary": "List subjects"}, "post": {"summary": "Create subject"}},
            "/timetables": {"get": {"summary": "List timetable slots"}, "post": {"summary": "Create timetable slot"}},
            "/materials": {"get": {"summary": "List course materials"}, "post": {"summary": "Upload material"}},
            "/attendance": {"get": {"summary": "List attendance records"}},
            "/attendance/summary": {"get": {"summary": "Subject-wise attendance summary"}},
            "/attendance/mark": {"post": {"summary": "Batch mark/edit attendance with audit trail"}},
            "/assignments": {"get": {"summary": "List assignments"}, "post": {"summary": "Create assignment"}},
            "/assignments/{id}/submit": {"post": {"summary": "Submit assignment"}},
            "/assignments/submissions/{id}/grade": {"put": {"summary": "Grade submission"}},
            "/examinations": {"get": {"summary": "List exam schedules"}, "post": {"summary": "Create exam"}},
            "/marks": {"get": {"summary": "List marks"}, "post": {"summary": "Enter/update marks"}},
            "/results": {"get": {"summary": "List published results"}},
            "/results/publish": {"post": {"summary": "Publish semester results & compute SGPA/CGPA"}},
            "/fees": {"get": {"summary": "List fee invoices"}, "post": {"summary": "Create fee invoice"}},
            "/fees/{id}/pay": {"post": {"summary": "Record fee payment"}},
            "/leaves": {"get": {"summary": "List leave requests"}, "post": {"summary": "Submit leave request"}},
            "/leaves/{id}/review": {"put": {"summary": "Approve/reject leave request"}},
            "/announcements": {"get": {"summary": "List announcements"}, "post": {"summary": "Publish announcement"}},
            "/notifications": {"get": {"summary": "List user notifications"}},
            "/messages": {"get": {"summary": "List direct messages"}, "post": {"summary": "Send message"}},
            "/reports/academic/pdf": {"get": {"summary": "Download academic transcript PDF"}},
            "/reports/attendance/excel": {"get": {"summary": "Download attendance Excel workbook"}},
            "/reports/fees/pdf": {"get": {"summary": "Download fee statement PDF"}},
        },
    }
    return jsonify(spec)


@portal_bp.route("/docs", methods=["GET"])
def swagger_ui():
    """Serve interactive Swagger UI powered by /api/v1/openapi.json."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Smart Campus API Docs</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" />
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.onload = () => {
      SwaggerUIBundle({ url: '/api/v1/openapi.json', dom_id: '#swagger-ui' });
    };
  </script>
</body>
</html>"""
    return html, 200, {"Content-Type": "text/html"}
