from flask import Blueprint, request
from marshmallow import ValidationError

from app.extensions import db
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Course, CourseMaterial, Department, Enrollment, Subject, Timetable
from app.models.user import Faculty, Student
from app.schemas.academic_schema import CourseSchema, DepartmentSchema, SubjectSchema, TimetableSchema
from app.utils.responses import error_response, paginate_query, success_response
from app.utils.validators import save_uploaded_file

academics_bp = Blueprint("academics", __name__, url_prefix="/api/v1")


# ---------- Public Catalog (for registration forms & campus explorer) ----------
@academics_bp.route("/catalog", methods=["GET"])
def public_catalog():
    departments = [d.to_dict() for d in Department.query.order_by(Department.name).all()]
    courses = [c.to_dict() for c in Course.query.order_by(Course.name).all()]
    return success_response({"departments": departments, "courses": courses}, "Catalog loaded")


# ---------- Departments ----------
@academics_bp.route("/departments", methods=["GET"])
@require_roles()
def list_departments():
    search = (request.args.get("search") or "").strip()
    query = Department.query
    if search:
        like = f"%{search}%"
        query = query.filter((Department.name.ilike(like)) | (Department.code.ilike(like)))
    items, meta = paginate_query(query.order_by(Department.name))
    return success_response(items, "Departments fetched", meta=meta)


@academics_bp.route("/departments", methods=["POST"])
@require_roles("admin")
def create_department():
    try:
        payload = DepartmentSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    if Department.query.filter((Department.code == payload["code"].upper()) | (Department.name == payload["name"])).first():
        return error_response("Department code or name already exists", 409)

    dept = Department(
        code=payload["code"].upper(),
        name=payload["name"].strip(),
        description=payload.get("description"),
        building=payload.get("building"),
        head_name=payload.get("head_name"),
    )
    db.session.add(dept)
    db.session.flush()
    record_audit_log(get_current_user().id, "DEPARTMENT_CREATED", "Department", dept.id, {"code": dept.code})
    db.session.commit()
    return success_response(dept.to_dict(), "Department created", 201)


@academics_bp.route("/departments/<int:dept_id>", methods=["PUT"])
@require_roles("admin")
def update_department(dept_id: int):
    dept = db.session.get(Department, dept_id)
    if not dept:
        return error_response("Department not found", 404)
    try:
        payload = DepartmentSchema().load(request.get_json(silent=True) or {}, partial=True)
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    for key, val in payload.items():
        setattr(dept, key, val.upper() if key == "code" else val)
    record_audit_log(get_current_user().id, "DEPARTMENT_UPDATED", "Department", dept.id)
    db.session.commit()
    return success_response(dept.to_dict(), "Department updated")


@academics_bp.route("/departments/<int:dept_id>", methods=["DELETE"])
@require_roles("admin")
def delete_department(dept_id: int):
    dept = db.session.get(Department, dept_id)
    if not dept:
        return error_response("Department not found", 404)
    db.session.delete(dept)
    record_audit_log(get_current_user().id, "DEPARTMENT_DELETED", "Department", dept_id)
    db.session.commit()
    return success_response(None, "Department deleted")


# ---------- Courses ----------
@academics_bp.route("/courses", methods=["GET"])
@require_roles()
def list_courses():
    dept_id = request.args.get("department_id", type=int)
    search = (request.args.get("search") or "").strip()
    query = Course.query
    if dept_id:
        query = query.filter_by(department_id=dept_id)
    if search:
        like = f"%{search}%"
        query = query.filter((Course.name.ilike(like)) | (Course.code.ilike(like)))
    items, meta = paginate_query(query.order_by(Course.code))
    return success_response(items, "Courses fetched", meta=meta)


@academics_bp.route("/courses", methods=["POST"])
@require_roles("admin")
def create_course():
    try:
        payload = CourseSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    if not db.session.get(Department, payload["department_id"]):
        return error_response("Department not found", 404)
    if Course.query.filter_by(code=payload["code"].upper()).first():
        return error_response("Course code already exists", 409)

    course = Course(
        department_id=payload["department_id"],
        code=payload["code"].upper(),
        name=payload["name"].strip(),
        duration_semesters=payload["duration_semesters"],
        total_credits=payload["total_credits"],
        description=payload.get("description"),
    )
    db.session.add(course)
    db.session.flush()
    record_audit_log(get_current_user().id, "COURSE_CREATED", "Course", course.id, {"code": course.code})
    db.session.commit()
    return success_response(course.to_dict(), "Course created", 201)


@academics_bp.route("/courses/<int:course_id>", methods=["PUT"])
@require_roles("admin")
def update_course(course_id: int):
    course = db.session.get(Course, course_id)
    if not course:
        return error_response("Course not found", 404)
    try:
        payload = CourseSchema().load(request.get_json(silent=True) or {}, partial=True)
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    for key, val in payload.items():
        setattr(course, key, val.upper() if key == "code" else val)
    record_audit_log(get_current_user().id, "COURSE_UPDATED", "Course", course.id)
    db.session.commit()
    return success_response(course.to_dict(), "Course updated")


@academics_bp.route("/courses/<int:course_id>", methods=["DELETE"])
@require_roles("admin")
def delete_course(course_id: int):
    course = db.session.get(Course, course_id)
    if not course:
        return error_response("Course not found", 404)
    db.session.delete(course)
    record_audit_log(get_current_user().id, "COURSE_DELETED", "Course", course_id)
    db.session.commit()
    return success_response(None, "Course deleted")


# ---------- Subjects ----------
@academics_bp.route("/subjects", methods=["GET"])
@require_roles()
def list_subjects():
    user = get_current_user()
    course_id = request.args.get("course_id", type=int)
    semester = request.args.get("semester", type=int)
    faculty_id = request.args.get("faculty_id", type=int)
    search = (request.args.get("search") or "").strip()

    query = Subject.query
    if user.role == "student" and user.student_profile and request.args.get("mine") == "true":
        enrolled_ids = [e.subject_id for e in user.student_profile.enrollments]
        query = query.filter(Subject.id.in_(enrolled_ids)) if enrolled_ids else query.filter(Subject.id == -1)
    elif user.role == "faculty" and user.faculty_profile and request.args.get("mine") == "true":
        query = query.filter_by(faculty_id=user.faculty_profile.id)

    if course_id:
        query = query.filter_by(course_id=course_id)
    if semester:
        query = query.filter_by(semester=semester)
    if faculty_id:
        query = query.filter_by(faculty_id=faculty_id)
    if search:
        like = f"%{search}%"
        query = query.filter((Subject.name.ilike(like)) | (Subject.code.ilike(like)))

    items, meta = paginate_query(query.order_by(Subject.semester, Subject.code))
    return success_response(items, "Subjects fetched", meta=meta)


@academics_bp.route("/subjects", methods=["POST"])
@require_roles("admin")
def create_subject():
    try:
        payload = SubjectSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    if not db.session.get(Course, payload["course_id"]):
        return error_response("Course not found", 404)
    if payload.get("faculty_id") and not db.session.get(Faculty, payload["faculty_id"]):
        return error_response("Faculty member not found", 404)
    if Subject.query.filter_by(code=payload["code"].upper()).first():
        return error_response("Subject code already exists", 409)

    subject = Subject(
        course_id=payload["course_id"],
        faculty_id=payload.get("faculty_id"),
        code=payload["code"].upper(),
        name=payload["name"].strip(),
        semester=payload["semester"],
        credits=payload["credits"],
        description=payload.get("description"),
    )
    db.session.add(subject)
    db.session.flush()
    record_audit_log(get_current_user().id, "SUBJECT_CREATED", "Subject", subject.id, {"code": subject.code})
    db.session.commit()
    return success_response(subject.to_dict(), "Subject created", 201)


@academics_bp.route("/subjects/<int:subject_id>", methods=["PUT"])
@require_roles("admin", "faculty")
def update_subject(subject_id: int):
    subject = db.session.get(Subject, subject_id)
    if not subject:
        return error_response("Subject not found", 404)
    user = get_current_user()
    if user.role == "faculty" and (not user.faculty_profile or subject.faculty_id != user.faculty_profile.id):
        return error_response("You can only update subjects assigned to you", 403)
    try:
        payload = SubjectSchema().load(request.get_json(silent=True) or {}, partial=True)
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    for key, val in payload.items():
        if user.role == "faculty" and key in ("course_id", "faculty_id", "code"):
            continue
        setattr(subject, key, val.upper() if key == "code" else val)
    record_audit_log(user.id, "SUBJECT_UPDATED", "Subject", subject.id)
    db.session.commit()
    return success_response(subject.to_dict(), "Subject updated")


@academics_bp.route("/subjects/<int:subject_id>", methods=["DELETE"])
@require_roles("admin")
def delete_subject(subject_id: int):
    subject = db.session.get(Subject, subject_id)
    if not subject:
        return error_response("Subject not found", 404)
    db.session.delete(subject)
    record_audit_log(get_current_user().id, "SUBJECT_DELETED", "Subject", subject_id)
    db.session.commit()
    return success_response(None, "Subject deleted")


# ---------- Enrollments ----------
@academics_bp.route("/enrollments", methods=["POST"])
@require_roles("admin")
def enroll_student():
    data = request.get_json(silent=True) or {}
    student_id = data.get("student_id")
    subject_id = data.get("subject_id")
    if not student_id or not subject_id:
        return error_response("student_id and subject_id are required", 400)
    if not db.session.get(Student, student_id) or not db.session.get(Subject, subject_id):
        return error_response("Student or Subject not found", 404)
    existing = Enrollment.query.filter_by(student_id=student_id, subject_id=subject_id).first()
    if existing:
        return error_response("Student is already enrolled in this subject", 409)
    enrollment = Enrollment(student_id=student_id, subject_id=subject_id)
    db.session.add(enrollment)
    db.session.commit()
    return success_response(enrollment.to_dict(), "Student enrolled", 201)


# ---------- Timetables ----------
@academics_bp.route("/timetables", methods=["GET"])
@require_roles()
def list_timetables():
    user = get_current_user()
    query = Timetable.query
    if user.role == "student" and user.student_profile:
        enrolled_ids = [e.subject_id for e in user.student_profile.enrollments]
        if enrolled_ids:
            query = query.filter(Timetable.subject_id.in_(enrolled_ids))
        else:
            query = query.filter_by(semester=user.student_profile.semester)
    elif user.role == "faculty" and user.faculty_profile:
        query = query.filter_by(faculty_id=user.faculty_profile.id)

    day = request.args.get("day_of_week")
    semester = request.args.get("semester", type=int)
    if day:
        query = query.filter_by(day_of_week=day)
    if semester:
        query = query.filter_by(semester=semester)

    slots = [t.to_dict() for t in query.order_by(Timetable.day_of_week, Timetable.start_time).all()]
    return success_response(slots, "Timetable fetched")


@academics_bp.route("/timetables", methods=["POST"])
@require_roles("admin")
def create_timetable():
    try:
        payload = TimetableSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)
    subj = db.session.get(Subject, payload["subject_id"])
    if not subj:
        return error_response("Subject not found", 404)
    slot = Timetable(
        subject_id=payload["subject_id"],
        faculty_id=payload.get("faculty_id") or subj.faculty_id,
        day_of_week=payload["day_of_week"],
        start_time=payload["start_time"],
        end_time=payload["end_time"],
        room_number=payload["room_number"],
        section=payload["section"],
        semester=payload["semester"],
    )
    db.session.add(slot)
    db.session.flush()
    record_audit_log(get_current_user().id, "TIMETABLE_CREATED", "Timetable", slot.id)
    db.session.commit()
    return success_response(slot.to_dict(), "Timetable slot created", 201)


@academics_bp.route("/timetables/<int:slot_id>", methods=["DELETE"])
@require_roles("admin")
def delete_timetable(slot_id: int):
    slot = db.session.get(Timetable, slot_id)
    if not slot:
        return error_response("Timetable slot not found", 404)
    db.session.delete(slot)
    record_audit_log(get_current_user().id, "TIMETABLE_DELETED", "Timetable", slot_id)
    db.session.commit()
    return success_response(None, "Timetable slot deleted")


# ---------- Course Materials ----------
@academics_bp.route("/materials", methods=["GET"])
@require_roles()
def list_materials():
    user = get_current_user()
    subject_id = request.args.get("subject_id", type=int)
    query = CourseMaterial.query
    if user.role == "student" and user.student_profile:
        enrolled_ids = [e.subject_id for e in user.student_profile.enrollments]
        if enrolled_ids:
            query = query.filter(CourseMaterial.subject_id.in_(enrolled_ids))
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    items, meta = paginate_query(query.order_by(CourseMaterial.created_at.desc()))
    return success_response(items, "Course materials fetched", meta=meta)


@academics_bp.route("/materials", methods=["POST"])
@require_roles("faculty", "admin")
def upload_material():
    user = get_current_user()
    subject_id = request.form.get("subject_id", type=int) or (request.get_json(silent=True) or {}).get("subject_id")
    title = (request.form.get("title") or (request.get_json(silent=True) or {}).get("title") or "").strip()
    description = request.form.get("description") or (request.get_json(silent=True) or {}).get("description")
    material_type = request.form.get("material_type") or (request.get_json(silent=True) or {}).get("material_type") or "notes"

    if not subject_id or not title:
        return error_response("subject_id and title are required", 400)
    subject = db.session.get(Subject, subject_id)
    if not subject:
        return error_response("Subject not found", 404)

    file_url = None
    file_name = "reference.txt"
    if "file" in request.files and request.files["file"].filename:
        try:
            file_url, file_name = save_uploaded_file(request.files["file"], subfolder="materials")
        except ValueError as exc:
            return error_response(str(exc), 400)
    else:
        data = request.get_json(silent=True) or {}
        file_url = data.get("file_url")
        file_name = data.get("file_name", "material-link")
    if not file_url:
        return error_response("Please upload a file or provide a resource URL", 400)

    faculty_id = user.faculty_profile.id if user.faculty_profile else subject.faculty_id
    material = CourseMaterial(
        subject_id=subject.id,
        faculty_id=faculty_id,
        title=title,
        description=description,
        material_type=material_type,
        file_url=file_url,
        file_name=file_name,
    )
    db.session.add(material)
    db.session.flush()
    record_audit_log(user.id, "MATERIAL_UPLOADED", "CourseMaterial", material.id, {"subject_id": subject.id})
    db.session.commit()
    return success_response(material.to_dict(), "Course material uploaded", 201)


@academics_bp.route("/materials/<int:material_id>", methods=["DELETE"])
@require_roles("faculty", "admin")
def delete_material(material_id: int):
    material = db.session.get(CourseMaterial, material_id)
    if not material:
        return error_response("Material not found", 404)
    db.session.delete(material)
    db.session.commit()
    return success_response(None, "Course material deleted")
