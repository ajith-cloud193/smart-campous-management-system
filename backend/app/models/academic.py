from app.extensions import db
from app.models.base import TimestampMixin


class Department(TimestampMixin, db.Model):
    """Academic department table."""

    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False, unique=True, index=True)
    name = db.Column(db.String(150), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    building = db.Column(db.String(100), nullable=True)
    head_name = db.Column(db.String(150), nullable=True)

    courses = db.relationship("Course", back_populates="department", cascade="all, delete-orphan")
    students = db.relationship("Student", back_populates="department")
    faculty_members = db.relationship("Faculty", back_populates="department")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "building": self.building,
            "head_name": self.head_name,
            "course_count": len(self.courses),
            "student_count": len(self.students),
            "faculty_count": len(self.faculty_members),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Course(TimestampMixin, db.Model):
    """Degree / academic program table."""

    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True)
    code = db.Column(db.String(30), nullable=False, unique=True, index=True)
    name = db.Column(db.String(150), nullable=False)
    duration_semesters = db.Column(db.Integer, nullable=False, default=8)
    total_credits = db.Column(db.Integer, nullable=False, default=160)
    description = db.Column(db.Text, nullable=True)

    department = db.relationship("Department", back_populates="courses")
    subjects = db.relationship("Subject", back_populates="course", cascade="all, delete-orphan")
    students = db.relationship("Student", back_populates="course")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "department_code": self.department.code if self.department else None,
            "code": self.code,
            "name": self.name,
            "duration_semesters": self.duration_semesters,
            "total_credits": self.total_credits,
            "description": self.description,
            "subject_count": len(self.subjects),
            "student_count": len(self.students),
        }


class Subject(TimestampMixin, db.Model):
    """Course subject / module table with faculty assignment."""

    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True, index=True)
    code = db.Column(db.String(30), nullable=False, unique=True, index=True)
    name = db.Column(db.String(150), nullable=False)
    semester = db.Column(db.Integer, nullable=False, default=1, index=True)
    credits = db.Column(db.Integer, nullable=False, default=4)
    description = db.Column(db.Text, nullable=True)

    course = db.relationship("Course", back_populates="subjects")
    faculty = db.relationship("Faculty", back_populates="subjects")
    enrollments = db.relationship("Enrollment", back_populates="subject", cascade="all, delete-orphan")
    timetables = db.relationship("Timetable", back_populates="subject", cascade="all, delete-orphan")
    attendance_records = db.relationship("Attendance", back_populates="subject", cascade="all, delete-orphan")
    assignments = db.relationship("Assignment", back_populates="subject", cascade="all, delete-orphan")
    examinations = db.relationship("Examination", back_populates="subject", cascade="all, delete-orphan")
    marks = db.relationship("Mark", back_populates="subject", cascade="all, delete-orphan")
    materials = db.relationship("CourseMaterial", back_populates="subject", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "course_id": self.course_id,
            "course_name": self.course.name if self.course else None,
            "course_code": self.course.code if self.course else None,
            "faculty_id": self.faculty_id,
            "faculty_name": self.faculty.user.full_name if self.faculty and self.faculty.user else None,
            "code": self.code,
            "name": self.name,
            "semester": self.semester,
            "credits": self.credits,
            "description": self.description,
            "enrolled_count": len(self.enrollments),
        }


class Enrollment(TimestampMixin, db.Model):
    """Student-subject enrollment mapping."""

    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    academic_year = db.Column(db.String(20), nullable=False, default="2026-2027")
    status = db.Column(db.String(30), nullable=False, default="enrolled")

    student = db.relationship("Student", back_populates="enrollments")
    subject = db.relationship("Subject", back_populates="enrollments")

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", "academic_year", name="uq_enrollment_student_subject_year"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_code": self.student.student_code if self.student else None,
            "student_name": self.student.user.full_name if self.student and self.student.user else None,
            "subject_id": self.subject_id,
            "subject_code": self.subject.code if self.subject else None,
            "subject_name": self.subject.name if self.subject else None,
            "academic_year": self.academic_year,
            "status": self.status,
        }


class Timetable(TimestampMixin, db.Model):
    """Weekly class timetable slots."""

    __tablename__ = "timetables"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True, index=True)
    day_of_week = db.Column(db.String(15), nullable=False, index=True)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    room_number = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False, default="A")
    semester = db.Column(db.Integer, nullable=False, default=1)

    subject = db.relationship("Subject", back_populates="timetables")
    faculty = db.relationship("Faculty", back_populates="timetables")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject_id": self.subject_id,
            "subject_code": self.subject.code if self.subject else None,
            "subject_name": self.subject.name if self.subject else None,
            "faculty_id": self.faculty_id,
            "faculty_name": self.faculty.user.full_name if self.faculty and self.faculty.user else None,
            "day_of_week": self.day_of_week,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "room_number": self.room_number,
            "section": self.section,
            "semester": self.semester,
        }


class CourseMaterial(TimestampMixin, db.Model):
    """Study materials, slides, and reference documents uploaded by faculty."""

    __tablename__ = "course_materials"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    material_type = db.Column(db.String(40), nullable=False, default="notes")
    file_url = db.Column(db.String(500), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)

    subject = db.relationship("Subject", back_populates="materials")
    faculty = db.relationship("Faculty", back_populates="materials")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject_id": self.subject_id,
            "subject_code": self.subject.code if self.subject else None,
            "subject_name": self.subject.name if self.subject else None,
            "faculty_id": self.faculty_id,
            "faculty_name": self.faculty.user.full_name if self.faculty and self.faculty.user else None,
            "title": self.title,
            "description": self.description,
            "material_type": self.material_type,
            "file_url": self.file_url,
            "file_name": self.file_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class SystemSetting(TimestampMixin, db.Model):
    """Dynamic system configuration key-value settings managed by administrators."""

    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), nullable=False, unique=True, index=True)
    value = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(50), nullable=False, default="general")
    description = db.Column(db.String(300), nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "category": self.category,
            "description": self.description,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
