"""User schemas."""
from marshmallow import Schema, fields, validate


class UserSchema(Schema):
    """User response schema."""
    id = fields.Int(dump_only=True)
    username = fields.Str()
    email = fields.Email()
    created_at = fields.DateTime(dump_only=True)


class UserRegisterSchema(Schema):
    """User registration schema."""
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6), load_only=True)


class UserLoginSchema(Schema):
    """User login schema."""
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)
