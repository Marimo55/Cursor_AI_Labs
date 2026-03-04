"""Comment schemas."""
from marshmallow import Schema, fields, validate


class AuthorSchema(Schema):
    """Nested author schema."""
    id = fields.Int()
    username = fields.Str()


class CommentSchema(Schema):
    """Comment response schema."""
    id = fields.Int(dump_only=True)
    content = fields.Str()
    created_at = fields.DateTime(dump_only=True)
    author = fields.Nested(AuthorSchema)


class CommentCreateSchema(Schema):
    """Comment creation schema."""
    content = fields.Str(required=True, validate=validate.Length(min=1))
