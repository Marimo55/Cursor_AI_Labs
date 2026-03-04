"""Category schemas."""
from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    """Category response schema."""
    id = fields.Int(dump_only=True)
    name = fields.Str()
    slug = fields.Str()
    created_at = fields.DateTime(dump_only=True)


class CategoryCreateSchema(Schema):
    """Category creation schema."""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
