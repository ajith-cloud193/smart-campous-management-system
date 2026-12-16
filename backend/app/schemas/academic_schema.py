from marshmallow import Schema, fields, validate


class DepartmentSchema(Schema):
    code = fields.String(required=True, validate=validate.Length(min=2, max=20))
    name = fields.String(required=True, validate=validate.Length(min=2, max=150))
    description = fields.String(load_default=None, allow_none=True)
    building = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=100))
    head_name = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=150))


class CourseSchema(Schema):
    department_id = fields.Integer(required=True)
    code = fields.String(required=True, validate=validate.Length(min=2, max=30))
    name = fields.String(required=True, validate=validate.Length(min=2, max=150))
    duration_semesters = fields.Integer(load_default=8, validate=validate.Range(min=1, max=16))
    total_credits = fields.Integer(load_default=160, validate=validate.Range(min=10, max=400))
    description = fields.String(load_default=None, allow_none=True)


class SubjectSchema(Schema):
    course_id = fields.Integer(required=True)
    faculty_id = fields.Integer(load_default=None, allow_none=True)
    code = fields.String(required=True, validate=validate.Length(min=2, max=30))
    name = fields.String(required=True, validate=validate.Length(min=2, max=150))
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=16))
    credits = fields.Integer(load_default=4, validate=validate.Range(min=1, max=12))
    description = fields.String(load_default=None, allow_none=True)


class TimetableSchema(Schema):
    subject_id = fields.Integer(required=True)
    faculty_id = fields.Integer(load_default=None, allow_none=True)
    day_of_week = fields.String(
        required=True,
        validate=validate.OneOf(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]),
    )
    start_time = fields.String(required=True, validate=validate.Length(min=4, max=10))
    end_time = fields.String(required=True, validate=validate.Length(min=4, max=10))
    room_number = fields.String(required=True, validate=validate.Length(min=1, max=50))
    section = fields.String(load_default="A", validate=validate.Length(max=10))
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=16))


class AttendanceBatchSchema(Schema):
    subject_id = fields.Integer(required=True)
    date = fields.Date(required=True)
    records = fields.List(
        fields.Dict(keys=fields.String(), values=fields.Raw()),
        required=True,
        validate=validate.Length(min=1),
    )


class AssignmentSchema(Schema):
    subject_id = fields.Integer(required=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=200))
    description = fields.String(required=True, validate=validate.Length(min=2))
    due_date = fields.String(required=True)
    max_marks = fields.Float(load_default=100.0, validate=validate.Range(min=1, max=1000))


class MarkEntrySchema(Schema):
    student_id = fields.Integer(required=True)
    subject_id = fields.Integer(required=True)
    examination_id = fields.Integer(load_default=None, allow_none=True)
    internal_marks = fields.Float(required=True, validate=validate.Range(min=0, max=100))
    external_marks = fields.Float(required=True, validate=validate.Range(min=0, max=100))
    max_marks = fields.Float(load_default=100.0, validate=validate.Range(min=1, max=200))
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=16))


class ExaminationSchema(Schema):
    subject_id = fields.Integer(required=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    exam_type = fields.String(load_default="final", validate=validate.OneOf(["internal", "midterm", "final", "practical"]))
    exam_date = fields.Date(required=True)
    start_time = fields.String(required=True, validate=validate.Length(min=4, max=10))
    end_time = fields.String(required=True, validate=validate.Length(min=4, max=10))
    venue = fields.String(required=True, validate=validate.Length(min=2, max=100))
    max_marks = fields.Float(load_default=100.0, validate=validate.Range(min=1, max=500))
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=16))


class FeeSchema(Schema):
    student_id = fields.Integer(required=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=16))
    amount = fields.Float(required=True, validate=validate.Range(min=1))
    due_date = fields.Date(required=True)


class LeaveRequestSchema(Schema):
    leave_type = fields.String(load_default="medical", validate=validate.OneOf(["medical", "personal", "academic", "emergency"]))
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)
    reason = fields.String(required=True, validate=validate.Length(min=5, max=2000))


class AnnouncementSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=3, max=200))
    content = fields.String(required=True, validate=validate.Length(min=5))
    category = fields.String(load_default="general", validate=validate.Length(max=50))
    priority = fields.String(load_default="normal", validate=validate.OneOf(["low", "normal", "high", "urgent"]))
    target_role = fields.String(load_default="all", validate=validate.OneOf(["all", "student", "faculty", "admin"]))
    department_id = fields.Integer(load_default=None, allow_none=True)
    is_pinned = fields.Boolean(load_default=False)
