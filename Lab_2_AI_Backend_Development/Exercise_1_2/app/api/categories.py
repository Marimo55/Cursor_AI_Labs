"""Categories API endpoints."""
from flask import request
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.extensions import db
from app.models import Category
from app.schemas.category import CategorySchema, CategoryCreateSchema
from app.utils.helpers import slugify

ns = Namespace('categories', description='Category operations')

category_model = ns.model('Category', {
    'id': fields.Integer(description='Category ID'),
    'name': fields.String(description='Category name'),
    'slug': fields.String(description='URL slug'),
    'created_at': fields.DateTime(description='Creation date'),
})

category_create_model = ns.model('CategoryCreate', {
    'name': fields.String(required=True, description='Category name'),
})


@ns.route('')
class CategoryList(Resource):
    @ns.doc('list_categories')
    @ns.response(200, 'List of categories')
    def get(self):
        """Get all categories."""
        categories = Category.query.order_by(Category.name).all()
        schema = CategorySchema(many=True)
        return {'categories': schema.dump(categories)}, 200

    @ns.doc('create_category', security=['Bearer Auth'])
    @ns.expect(category_create_model)
    @ns.response(201, 'Category created')
    @ns.response(400, 'Validation error')
    @ns.response(409, 'Category already exists')
    @jwt_required()
    def post(self):
        """Create a new category."""
        schema = CategoryCreateSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        if Category.query.filter_by(name=data['name']).first():
            return {'message': 'Category already exists'}, 409

        slug = slugify(data['name'])
        category = Category(name=data['name'], slug=slug)
        db.session.add(category)
        db.session.commit()

        schema_out = CategorySchema()
        return schema_out.dump(category), 201
