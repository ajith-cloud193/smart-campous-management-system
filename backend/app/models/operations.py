from app.extensions import db
from app.models.base import TimestampMixin, utc_now


class Fee(TimestampMixin, db.Model):
    """Student fee invoice table."""

    __tablename__ = "fees"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    semester = db.Column(db.Integer, nullable=False, default=1)
    amount = db.Column(db.Float, nullable=False)
    paid_amount = db.Column(db.Float, nullable=False, default=0.0)
    due_date = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(30), nullable=False, default="pending", index=True)  # pending | partial | paid | overdue

    student = db.relationship("Student", back_populates="fees")
    payments = db.relationship("Payment", back_populates="fee", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_code": self.student.student_code if self.student else None,
            "student_name": self.student.user.full_name if self.student and self.student.user else None,
            "title": self.title,
            "semester": self.semester,
            "amount": round(self.amount, 2),
            "paid_amount": round(self.paid_amount, 2),
            "balance": round(max(0.0, self.amount - self.paid_amount), 2),
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "status": self.status,
        }


class Payment(TimestampMixin, db.Model):
    """Individual fee payment transactions."""

    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    fee_id = db.Column(db.Integer, db.ForeignKey("fees.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False, default="online")
    transaction_ref = db.Column(db.String(100), nullable=False, unique=True, index=True)
    paid_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    recorded_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    fee = db.relationship("Fee", back_populates="payments")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "fee_id": self.fee_id,
            "amount": round(self.amount, 2),
            "payment_method": self.payment_method,
            "transaction_ref": self.transaction_ref,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
        }


class LeaveRequest(TimestampMixin, db.Model):
    """Student leave requests reviewed by faculty or admin."""

    __tablename__ = "leave_requests"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    leave_type = db.Column(db.String(40), nullable=False, default="medical")
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="pending", index=True)  # pending | approved | rejected
    reviewed_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    review_remarks = db.Column(db.String(300), nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)

    student = db.relationship("Student", back_populates="leave_requests")
    reviewed_by = db.relationship("User", foreign_keys=[reviewed_by_user_id])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "student_code": self.student.student_code if self.student else None,
            "student_name": self.student.user.full_name if self.student and self.student.user else None,
            "leave_type": self.leave_type,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "reason": self.reason,
            "status": self.status,
            "reviewed_by_name": self.reviewed_by.full_name if self.reviewed_by else None,
            "review_remarks": self.review_remarks,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Announcement(TimestampMixin, db.Model):
    """Campus-wide or role/department-targeted notices and announcements."""

    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default="general")
    priority = db.Column(db.String(20), nullable=False, default="normal")  # low | normal | high | urgent
    target_role = db.Column(db.String(30), nullable=False, default="all", index=True)  # all | student | faculty | admin
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    author_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    is_pinned = db.Column(db.Boolean, nullable=False, default=False)

    author = db.relationship("User", foreign_keys=[author_user_id])
    department = db.relationship("Department")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "category": self.category,
            "priority": self.priority,
            "target_role": self.target_role,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "author_name": self.author.full_name if self.author else "Campus System",
            "is_pinned": self.is_pinned,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Notification(TimestampMixin, db.Model):
    """User-level notifications with real-time WebSocket emission."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    notification_type = db.Column(db.String(40), nullable=False, default="info")
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    link = db.Column(db.String(255), nullable=True)

    user = db.relationship("User", back_populates="notifications")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
            "is_read": self.is_read,
            "link": self.link,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AuditLog(TimestampMixin, db.Model):
    """Immutable audit log for security events, attendance edits, and admin actions."""

    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    actor_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False, index=True)
    entity_type = db.Column(db.String(80), nullable=False, index=True)
    entity_id = db.Column(db.String(80), nullable=True)
    details = db.Column(db.JSON, nullable=True)
    ip_address = db.Column(db.String(64), nullable=True)

    actor = db.relationship("User", foreign_keys=[actor_user_id])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "actor_user_id": self.actor_user_id,
            "actor_name": self.actor.full_name if self.actor else "System",
            "actor_role": self.actor.role if self.actor else "system",
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class CommunicationMessage(TimestampMixin, db.Model):
    """Direct messaging between students and faculty."""

    __tablename__ = "communication_messages"

    id = db.Column(db.Integer, primary_key=True)
    sender_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_line = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)

    sender = db.relationship("User", foreign_keys=[sender_user_id])
    recipient = db.relationship("User", foreign_keys=[recipient_user_id])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "sender_user_id": self.sender_user_id,
            "sender_name": self.sender.full_name if self.sender else None,
            "sender_role": self.sender.role if self.sender else None,
            "recipient_user_id": self.recipient_user_id,
            "recipient_name": self.recipient.full_name if self.recipient else None,
            "recipient_role": self.recipient.role if self.recipient else None,
            "subject_line": self.subject_line,
            "body": self.body,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
