from app.extensions import db
from app.models.base import TimestampMixin, utc_now


class Attendance(TimestampMixin, db.Model):
    """Subject-wise attendance record with audit tracking on updates."""

    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, index=True)  # present | absent | late | excused
    marked_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    remarks = db.Column(db.String(255), nullable=True)

    student = db.relationship("Student", back_populates="attendance_records")
    subject = db.relationship("Subject", back_populates="attendance_records")
    marked_by = db.relationship("User", foreign_keys=[marked_by_user_id])

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", "date", name="uq_attendance_student_subject_date"),
        db.CheckConstraint("status IN ('present', 'absent', 'late', 'excused')", name="ck_attendance_status"),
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
            "date": self.date.isoformat() if self.date else None,
            "status": self.status,
            "marked_by_user_id": self.marked_by_user_id,
            "marked_by_name": self.marked_by.full_name if self.marked_by else None,
            "remarks": self.remarks,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Assignment(TimestampMixin, db.Model):
    """Faculty-created assignments with deadlines and max marks."""

    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False, index=True)
    max_marks = db.Column(db.Float, nullable=False, default=100.0)
    attachment_url = db.Column(db.String(500), nullable=True)

    subject = db.relationship("Subject", back_populates="assignments")
    faculty = db.relationship("Faculty", back_populates="assignments")
    submissions = db.relationship("Submission", back_populates="assignment", cascade="all, delete-orphan")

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
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "max_marks": self.max_marks,
            "attachment_url": self.attachment_url,
            "submission_count": len(self.submissions),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Submission(TimestampMixin, db.Model):
    """Student assignment submissions and faculty evaluations."""

    __tablename__ = "submissions"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    submission_text = db.Column(db.Text, nullable=True)
    file_url = db.Column(db.String(500), nullable=True)
    submitted_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    marks_obtained = db.Column(db.Float, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), nullable=False, default="submitted")  # submitted | graded | late

    assignment = db.relationship("Assignment", back_populates="submissions")
    student = db.relationship("Student", back_populates="submissions")

    __table_args__ = (
        db.UniqueConstraint("assignment_id", "student_id", name="uq_submission_assignment_student"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "assignment_id": self.assignment_id,
            "assignment_title": self.assignment.title if self.assignment else None,
            "max_marks": self.assignment.max_marks if self.assignment else None,
            "student_id": self.student_id,
            "student_code": self.student.student_code if self.student else None,
            "student_name": self.student.user.full_name if self.student and self.student.user else None,
            "submission_text": self.submission_text,
            "file_url": self.file_url,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "marks_obtained": self.marks_obtained,
            "feedback": self.feedback,
            "status": self.status,
        }


class Examination(TimestampMixin, db.Model):
    """Examination schedule table."""

    __tablename__ = "examinations"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    exam_type = db.Column(db.String(40), nullable=False, default="final")  # midterm | final | practical | internal
    exam_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    venue = db.Column(db.String(100), nullable=False)
    max_marks = db.Column(db.Float, nullable=False, default=100.0)
    semester = db.Column(db.Integer, nullable=False, default=1)

    subject = db.relationship("Subject", back_populates="examinations")
    marks = db.relationship("Mark", back_populates="examination", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject_id": self.subject_id,
            "subject_code": self.subject.code if self.subject else None,
            "subject_name": self.subject.name if self.subject else None,
            "title": self.title,
            "exam_type": self.exam_type,
            "exam_date": self.exam_date.isoformat() if self.exam_date else None,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "venue": self.venue,
            "max_marks": self.max_marks,
            "semester": self.semester,
        }


class Mark(TimestampMixin, db.Model):
    """Internal & exam marks per student per subject."""

    __tablename__ = "marks"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examinations.id", ondelete="SET NULL"), nullable=True, index=True)
    internal_marks = db.Column(db.Float, nullable=False, default=0.0)
    external_marks = db.Column(db.Float, nullable=False, default=0.0)
    total_marks = db.Column(db.Float, nullable=False, default=0.0)
    max_marks = db.Column(db.Float, nullable=False, default=100.0)
    grade = db.Column(db.String(5), nullable=False, default="F")
    grade_points = db.Column(db.Float, nullable=False, default=0.0)
    semester = db.Column(db.Integer, nullable=False, default=1)
    is_published = db.Column(db.Boolean, nullable=False, default=False, index=True)
    entered_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    student = db.relationship("Student", back_populates="marks")
    subject = db.relationship("Subject", back_populates="marks")
    examination = db.relationship("Examination", back_populates="marks")

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", "semester", name="uq_mark_student_subject_semester"),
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
            "credits": self.subject.credits if self.subject else 4,
            "examination_id": self.examination_id,
            "internal_marks": self.internal_marks,
            "external_marks": self.external_marks,
            "total_marks": self.total_marks,
            "max_marks": self.max_marks,
            "grade": self.grade,
            "grade_points": self.grade_points,
            "semester": self.semester,
            "is_published": self.is_published,
        }


class Result(TimestampMixin, db.Model):
    """Published semester GPA & cumulative CGPA results."""

    __tablename__ = "results"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    semester = db.Column(db.Integer, nullable=False, index=True)
    academic_year = db.Column(db.String(20), nullable=False, default="2026-2027")
    sgpa = db.Column(db.Float, nullable=False, default=0.0)
    cgpa = db.Column(db.Float, nullable=False, default=0.0)
    total_credits = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="PASS")  # PASS | FAIL | PENDING
    is_published = db.Column(db.Boolean, nullable=False, default=False, index=True)
    published_at = db.Column(db.DateTime, nullable=True)

    student = db.relationship("Student", back_populates="results")

    __table_args__ = (
        db.UniqueConstraint("student_id", "semester", name="uq_result_student_semester"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_code": self.student.student_code if self.student else None,
            "student_name": self.student.user.full_name if self.student and self.student.user else None,
            "semester": self.semester,
            "academic_year": self.academic_year,
            "sgpa": round(self.sgpa, 2),
            "cgpa": round(self.cgpa, 2),
            "total_credits": self.total_credits,
            "status": self.status,
            "is_published": self.is_published,
            "published_at": self.published_at.isoformat() if self.published_at else None,
        }
