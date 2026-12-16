from datetime import datetime, timedelta, timezone
import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.base import TimestampMixin, utc_now


class User(TimestampMixin, db.Model):
    """Core user account table for role-based authentication."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150), nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=True)
    avatar_url = db.Column(db.String(500), nullable=True)
    role = db.Column(db.String(30), nullable=False, index=True)  # student | faculty | admin
    is_active = db.Column(db.Boolean, nullable=False, default=True, index=True)
    is_approved = db.Column(db.Boolean, nullable=False, default=True, index=True)
    is_email_verified = db.Column(db.Boolean, nullable=False, default=False)
    email_verification_token = db.Column(db.String(128), nullable=True, index=True)
    last_login_at = db.Column(db.DateTime, nullable=True)
    preferred_theme = db.Column(db.String(20), nullable=False, default="dark")
    reduced_motion = db.Column(db.Boolean, nullable=False, default=False)

    student_profile = db.relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")
    faculty_profile = db.relationship("Faculty", back_populates="user", uselist=False, cascade="all, delete-orphan")
    admin_profile = db.relationship("Administrator", back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    reset_tokens = db.relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        db.CheckConstraint("role IN ('student', 'faculty', 'admin')", name="ck_users_role"),
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def generate_verification_token(self) -> str:
        token = secrets.token_urlsafe(32)
        self.email_verification_token = token
        return token

    def to_dict(self, include_profile: bool = True) -> dict:
        data = {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "avatar_url": self.avatar_url,
            "role": self.role,
            "is_active": self.is_active,
            "is_approved": self.is_approved,
            "is_email_verified": self.is_email_verified,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "preferred_theme": self.preferred_theme,
            "reduced_motion": self.reduced_motion,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_profile:
            if self.role == "student" and self.student_profile:
                data["profile"] = self.student_profile.to_dict(include_user=False)
            elif self.role == "faculty" and self.faculty_profile:
                data["profile"] = self.faculty_profile.to_dict(include_user=False)
            elif self.role == "admin" and self.admin_profile:
                data["profile"] = self.admin_profile.to_dict(include_user=False)
        return data


class Student(TimestampMixin, db.Model):
    """Student academic profile linked to User, Department, and Course."""

    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    student_code = db.Column(db.String(40), nullable=False, unique=True, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="SET NULL"), nullable=True, index=True)
    semester = db.Column(db.Integer, nullable=False, default=1)
    section = db.Column(db.String(10), nullable=False, default="A")
    batch_year = db.Column(db.Integer, nullable=False, default=2026)
    date_of_birth = db.Column(db.Date, nullable=True)
    address = db.Column(db.String(300), nullable=True)
    guardian_name = db.Column(db.String(150), nullable=True)
    guardian_phone = db.Column(db.String(30), nullable=True)
    cgpa = db.Column(db.Float, nullable=False, default=0.0)

    user = db.relationship("User", back_populates="student_profile")
    department = db.relationship("Department", back_populates="students")
    course = db.relationship("Course", back_populates="students")
    enrollments = db.relationship("Enrollment", back_populates="student", cascade="all, delete-orphan")
    attendance_records = db.relationship("Attendance", back_populates="student", cascade="all, delete-orphan")
    submissions = db.relationship("Submission", back_populates="student", cascade="all, delete-orphan")
    marks = db.relationship("Mark", back_populates="student", cascade="all, delete-orphan")
    results = db.relationship("Result", back_populates="student", cascade="all, delete-orphan")
    fees = db.relationship("Fee", back_populates="student", cascade="all, delete-orphan")
    leave_requests = db.relationship("LeaveRequest", back_populates="student", cascade="all, delete-orphan")

    def to_dict(self, include_user: bool = True) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "student_code": self.student_code,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "department_code": self.department.code if self.department else None,
            "course_id": self.course_id,
            "course_name": self.course.name if self.course else None,
            "course_code": self.course.code if self.course else None,
            "semester": self.semester,
            "section": self.section,
            "batch_year": self.batch_year,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "address": self.address,
            "guardian_name": self.guardian_name,
            "guardian_phone": self.guardian_phone,
            "cgpa": round(self.cgpa, 2),
        }
        if include_user and self.user:
            data["full_name"] = self.user.full_name
            data["email"] = self.user.email
            data["phone"] = self.user.phone
            data["avatar_url"] = self.user.avatar_url
            data["is_active"] = self.user.is_active
            data["is_approved"] = self.user.is_approved
        return data


class Faculty(TimestampMixin, db.Model):
    """Faculty profile linked to User and Department."""

    __tablename__ = "faculty"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    employee_code = db.Column(db.String(40), nullable=False, unique=True, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True)
    designation = db.Column(db.String(100), nullable=False, default="Assistant Professor")
    qualification = db.Column(db.String(150), nullable=True)
    specialization = db.Column(db.String(200), nullable=True)
    office_room = db.Column(db.String(50), nullable=True)
    joining_date = db.Column(db.Date, nullable=True)

    user = db.relationship("User", back_populates="faculty_profile")
    department = db.relationship("Department", back_populates="faculty_members")
    subjects = db.relationship("Subject", back_populates="faculty")
    timetables = db.relationship("Timetable", back_populates="faculty")
    assignments = db.relationship("Assignment", back_populates="faculty")
    materials = db.relationship("CourseMaterial", back_populates="faculty")

    def to_dict(self, include_user: bool = True) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "employee_code": self.employee_code,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "department_code": self.department.code if self.department else None,
            "designation": self.designation,
            "qualification": self.qualification,
            "specialization": self.specialization,
            "office_room": self.office_room,
            "joining_date": self.joining_date.isoformat() if self.joining_date else None,
        }
        if include_user and self.user:
            data["full_name"] = self.user.full_name
            data["email"] = self.user.email
            data["phone"] = self.user.phone
            data["avatar_url"] = self.user.avatar_url
            data["is_active"] = self.user.is_active
            data["is_approved"] = self.user.is_approved
        return data


class Administrator(TimestampMixin, db.Model):
    """Administrator profile table."""

    __tablename__ = "administrators"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    admin_code = db.Column(db.String(40), nullable=False, unique=True, index=True)
    title = db.Column(db.String(100), nullable=False, default="Campus Administrator")
    access_level = db.Column(db.String(50), nullable=False, default="super_admin")

    user = db.relationship("User", back_populates="admin_profile")

    def to_dict(self, include_user: bool = True) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "admin_code": self.admin_code,
            "title": self.title,
            "access_level": self.access_level,
        }
        if include_user and self.user:
            data["full_name"] = self.user.full_name
            data["email"] = self.user.email
            data["avatar_url"] = self.user.avatar_url
        return data


class PasswordResetToken(TimestampMixin, db.Model):
    """Secure one-time password reset token table."""

    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token = db.Column(db.String(128), nullable=False, unique=True, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, nullable=False, default=False)

    user = db.relationship("User", back_populates="reset_tokens")

    @classmethod
    def create_for_user(cls, user_id: int, valid_minutes: int = 30) -> "PasswordResetToken":
        return cls(
            user_id=user_id,
            token=secrets.token_urlsafe(36),
            expires_at=utc_now() + timedelta(minutes=valid_minutes),
        )

    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > utc_now()
