from datetime import datetime
import uuid

from flask import Blueprint, current_app, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)
from marshmallow import ValidationError

from app.extensions import db, limiter
from app.middleware.auth import get_current_user, record_audit_log, require_roles
from app.models.academic import Course, Department, Enrollment, Subject, SystemSetting
from app.models.base import utc_now
from app.models.user import Faculty, PasswordResetToken, Student, User
from app.schemas.auth_schema import (
    ChangePasswordSchema,
    ForgotPasswordSchema,
    LoginSchema,
    ProfileUpdateSchema,
    RegisterSchema,
    ResetPasswordSchema,
)
from app.services.email_service import send_email
from app.services.notification_service import create_notification
from app.utils.responses import error_response, success_response
from app.utils.validators import save_uploaded_file

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


def _generate_unique_code(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:6].upper()}"


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("20 per minute")
def register():
    """Register a new student or faculty member (faculty requires admin approval)."""
    try:
        payload = RegisterSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    email = payload["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        return error_response("An account with this email already exists", 409)

    role = payload["role"]
    auto_approve_setting = SystemSetting.query.filter_by(key="auto_approve_students").first()
    student_auto_approve = True if not auto_approve_setting else auto_approve_setting.value.lower() == "true"

    is_approved = student_auto_approve if role == "student" else False

    user = User(
        email=email,
        full_name=payload["full_name"].strip(),
        phone=payload.get("phone"),
        role=role,
        is_active=True,
        is_approved=is_approved,
        is_email_verified=False,
    )
    user.set_password(payload["password"])
    verification_token = user.generate_verification_token()
    db.session.add(user)
    db.session.flush()

    dept_id = payload.get("department_id")
    if dept_id and not db.session.get(Department, dept_id):
        db.session.rollback()
        return error_response("Selected department does not exist", 400)

    if role == "student":
        course_id = payload.get("course_id")
        if course_id and not db.session.get(Course, course_id):
            db.session.rollback()
            return error_response("Selected course does not exist", 400)
        student = Student(
            user_id=user.id,
            student_code=_generate_unique_code("STU"),
            department_id=dept_id,
            course_id=course_id,
            semester=payload.get("semester", 1),
            section=payload.get("section", "A"),
            batch_year=datetime.now().year,
        )
        db.session.add(student)
        db.session.flush()
        # Automatically enroll student in matching course/semester subjects if course provided
        if course_id:
            subjects = Subject.query.filter_by(course_id=course_id, semester=student.semester).all()
            for subj in subjects:
                db.session.add(Enrollment(student_id=student.id, subject_id=subj.id))
    else:
        faculty = Faculty(
            user_id=user.id,
            employee_code=_generate_unique_code("FAC"),
            department_id=dept_id,
            designation=payload.get("designation", "Assistant Professor"),
            qualification=payload.get("qualification"),
            specialization=payload.get("specialization"),
        )
        db.session.add(faculty)

    # Notify admins when a new registration needs approval
    if not is_approved:
        admins = User.query.filter_by(role="admin", is_active=True).all()
        for admin in admins:
            create_notification(
                admin.id,
                "New Account Approval Needed",
                f"{user.full_name} ({role}) registered and awaits approval.",
                notification_type="approval",
                link="/admin/users",
            )

    record_audit_log(user.id, "USER_REGISTERED", "User", user.id, {"role": role, "is_approved": is_approved})
    db.session.commit()

    verify_url = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:5173')}/verify-email?token={verification_token}"
    send_email(
        "Verify Your Smart Campus Account",
        [user.email],
        f"Hello {user.full_name},\n\nVerify your email by visiting: {verify_url}\n",
    )

    resp_data = {
        "user": user.to_dict(),
        "requires_approval": not is_approved,
    }
    if current_app.config.get("TESTING") or current_app.config.get("DEBUG"):
        resp_data["verification_token"] = verification_token

    message = (
        "Registration successful. Please verify your email and wait for administrator approval."
        if not is_approved
        else "Registration successful. You can now sign in."
    )
    return success_response(resp_data, message, 201)


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("30 per minute")
def login():
    """Authenticate user with email & password and issue JWT tokens."""
    try:
        payload = LoginSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    email = payload["email"].strip().lower()
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(payload["password"]):
        return error_response("Invalid email or password", 401)
    if not user.is_active:
        return error_response("Your account has been deactivated. Contact an administrator.", 403)
    if not user.is_approved:
        return error_response("Your account is pending administrator approval.", 403)

    user.last_login_at = utc_now()
    record_audit_log(user.id, "USER_LOGIN", "User", user.id, {"role": user.role})
    db.session.commit()

    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims={"role": user.role})

    return success_response(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user.to_dict(),
        },
        "Login successful",
    )


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Issue a new access token using a valid refresh token."""
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    if not user or not user.is_active or not user.is_approved:
        return error_response("Account is unavailable", 403)
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return success_response({"access_token": access_token}, "Token refreshed")


@auth_bp.route("/logout", methods=["POST"])
@require_roles()
def logout():
    """Record user logout event (client clears JWT tokens)."""
    user = get_current_user()
    record_audit_log(user.id, "USER_LOGOUT", "User", user.id)
    db.session.commit()
    return success_response(None, "Logged out successfully")


@auth_bp.route("/verify-email", methods=["POST"])
def verify_email():
    """Verify user email address using verification token."""
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    if not token:
        return error_response("Verification token is required", 400)
    user = User.query.filter_by(email_verification_token=token).first()
    if not user:
        return error_response("Invalid or expired verification token", 400)
    user.is_email_verified = True
    user.email_verification_token = None
    record_audit_log(user.id, "EMAIL_VERIFIED", "User", user.id)
    db.session.commit()
    return success_response({"user": user.to_dict()}, "Email verified successfully")


@auth_bp.route("/forgot-password", methods=["POST"])
@limiter.limit("10 per minute")
def forgot_password():
    """Generate a password reset token and email reset link."""
    try:
        payload = ForgotPasswordSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    email = payload["email"].strip().lower()
    user = User.query.filter_by(email=email).first()
    resp_data = {}
    if user:
        token_obj = PasswordResetToken.create_for_user(user.id)
        db.session.add(token_obj)
        record_audit_log(user.id, "PASSWORD_RESET_REQUESTED", "User", user.id)
        db.session.commit()
        reset_url = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:5173')}/reset-password?token={token_obj.token}"
        send_email(
            "Reset Your Smart Campus Password",
            [user.email],
            f"Hello {user.full_name},\n\nReset your password here (valid for 30 minutes): {reset_url}\n",
        )
        if current_app.config.get("TESTING") or current_app.config.get("DEBUG"):
            resp_data["reset_token"] = token_obj.token

    return success_response(resp_data, "If the email exists, password reset instructions have been sent.")


@auth_bp.route("/reset-password", methods=["POST"])
@limiter.limit("10 per minute")
def reset_password():
    """Reset password using a valid one-time token."""
    try:
        payload = ResetPasswordSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    token_obj = PasswordResetToken.query.filter_by(token=payload["token"]).first()
    if not token_obj or not token_obj.is_valid():
        return error_response("Invalid or expired password reset token", 400)

    user = db.session.get(User, token_obj.user_id)
    if not user:
        return error_response("User not found", 404)

    user.set_password(payload["new_password"])
    token_obj.is_used = True
    record_audit_log(user.id, "PASSWORD_RESET_COMPLETED", "User", user.id)
    db.session.commit()
    return success_response(None, "Password has been reset successfully")


@auth_bp.route("/change-password", methods=["POST"])
@require_roles()
def change_password():
    """Change password for authenticated user."""
    try:
        payload = ChangePasswordSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    user = get_current_user()
    if not user.check_password(payload["current_password"]):
        return error_response("Current password is incorrect", 400)

    user.set_password(payload["new_password"])
    record_audit_log(user.id, "PASSWORD_CHANGED", "User", user.id)
    db.session.commit()
    return success_response(None, "Password updated successfully")


@auth_bp.route("/me", methods=["GET"])
@require_roles()
def me():
    """Return authenticated user profile and portal details."""
    user = get_current_user()
    return success_response(user.to_dict(), "Profile fetched")


@auth_bp.route("/me", methods=["PUT"])
@require_roles()
def update_me():
    """Update authenticated user profile and accessibility/theme preferences."""
    try:
        payload = ProfileUpdateSchema().load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return error_response("Validation failed", 400, err.messages)

    user = get_current_user()
    for field in ("full_name", "phone", "preferred_theme", "reduced_motion"):
        if field in payload:
            setattr(user, field, payload[field])

    if user.role == "student" and user.student_profile:
        for field in ("address", "guardian_name", "guardian_phone"):
            if field in payload:
                setattr(user.student_profile, field, payload[field])
    elif user.role == "faculty" and user.faculty_profile:
        for field in ("qualification", "specialization", "office_room"):
            if field in payload:
                setattr(user.faculty_profile, field, payload[field])

    record_audit_log(user.id, "PROFILE_UPDATED", "User", user.id)
    db.session.commit()
    return success_response(user.to_dict(), "Profile updated successfully")


@auth_bp.route("/avatar", methods=["POST"])
@require_roles()
def upload_avatar():
    """Upload profile photo for authenticated user."""
    if "file" not in request.files:
        return error_response("No file provided", 400)
    try:
        file_url, _ = save_uploaded_file(request.files["file"], subfolder="avatars")
    except ValueError as exc:
        return error_response(str(exc), 400)
    if not file_url:
        return error_response("Invalid file", 400)

    user = get_current_user()
    user.avatar_url = file_url
    record_audit_log(user.id, "AVATAR_UPDATED", "User", user.id)
    db.session.commit()
    return success_response({"avatar_url": file_url, "user": user.to_dict()}, "Avatar uploaded successfully")
