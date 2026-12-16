from marshmallow import Schema, ValidationError, fields, validate, validates_schema


class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=8, max=128))
    full_name = fields.String(required=True, validate=validate.Length(min=2, max=150))
    role = fields.String(required=True, validate=validate.OneOf(["student", "faculty"]))
    phone = fields.String(load_default=None, validate=validate.Length(max=30))
    department_id = fields.Integer(load_default=None)
    course_id = fields.Integer(load_default=None)
    semester = fields.Integer(load_default=1, validate=validate.Range(min=1, max=12))
    section = fields.String(load_default="A", validate=validate.Length(min=1, max=10))
    designation = fields.String(load_default="Assistant Professor", validate=validate.Length(max=100))
    qualification = fields.String(load_default=None, validate=validate.Length(max=150))
    specialization = fields.String(load_default=None, validate=validate.Length(max=200))


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=1, max=128))


class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    token = fields.String(required=True, validate=validate.Length(min=10, max=256))
    new_password = fields.String(required=True, validate=validate.Length(min=8, max=128))


class ChangePasswordSchema(Schema):
    current_password = fields.String(required=True)
    new_password = fields.String(required=True, validate=validate.Length(min=8, max=128))

    @validates_schema
    def check_different(self, data, **kwargs):
        if data.get("current_password") == data.get("new_password"):
            raise ValidationError("New password must be different from current password", "new_password")


class ProfileUpdateSchema(Schema):
    full_name = fields.String(validate=validate.Length(min=2, max=150))
    phone = fields.String(allow_none=True, validate=validate.Length(max=30))
    preferred_theme = fields.String(validate=validate.OneOf(["dark", "light"]))
    reduced_motion = fields.Boolean()
    address = fields.String(allow_none=True, validate=validate.Length(max=300))
    guardian_name = fields.String(allow_none=True, validate=validate.Length(max=150))
    guardian_phone = fields.String(allow_none=True, validate=validate.Length(max=30))
    qualification = fields.String(allow_none=True, validate=validate.Length(max=150))
    specialization = fields.String(allow_none=True, validate=validate.Length(max=200))
    office_room = fields.String(allow_none=True, validate=validate.Length(max=50))
