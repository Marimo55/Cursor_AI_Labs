"""Post schemas."""
from marshmallow import Schema, fields, validate


class AuthorSchema(Schema):
    """Nested author schema."""
    id = fields.Int()
    username = fields.Str()


class CategoryNestedSchema(Schema):
    """Nested category schema."""
    id = fields.Int()
    name = fields.Str()
    slug = fields.Str()


class CommentNestedSchema(Schema):
    """Nested comment schema for post detail."""
    id = fields.Int()
    content = fields.Str()
    created_at = fields.DateTime()
    author = fields.Nested(AuthorSchema)


class PostSchema(Schema):
    """Post response schema."""
    id = fields.Int(dump_only=True)
    title = fields.Str()
    content = fields.Str()
    slug = fields.Str()
    published = fields.Bool()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    author = fields.Nested(AuthorSchema)
    category = fields.Nested(CategoryNestedSchema, allow_none=True)
    comments = fields.Nested(CommentNestedSchema, many=True)


class PostListSchema(Schema):
    """Post list schema (without full content)."""
    id = fields.Int(dump_only=True)
    title = fields.Str()
    slug = fields.Str()
    published = fields.Bool()
    created_at = fields.DateTime(dump_only=True)
    author = fields.Nested(AuthorSchema)
    category = fields.Nested(CategoryNestedSchema, allow_none=True)


class PostCreateSchema(Schema):
    """Post creation schema."""
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    content = fields.Str(required=True, validate=validate.Length(min=1))
    category_id = fields.Int(allow_none=True)
    published = fields.Bool(load_default=True)


class PostUpdateSchema(Schema):
    """Post update schema."""
    title = fields.Str(validate=validate.Length(min=1, max=200))
    content = fields.Str(validate=validate.Length(min=1))
    category_id = fields.Int(allow_none=True)
    published = fields.Bool()
