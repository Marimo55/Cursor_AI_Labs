"""Authentication API endpoints."""
from flask import request
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.extensions import db
from app.models import User
from app.schemas.user import UserRegisterSchema, UserLoginSchema, UserSchema

ns = Namespace('auth', description='Authentication operations')

register_model = ns.model('Register', {
    'username': fields.String(required=True, description='Username (min 3 chars)'),
    'email': fields.String(required=True, description='Email address'),
    'password': fields.String(required=True, description='Password (min 6 chars)')
})

login_model = ns.model('Login', {
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(required=True, description='Password')
})

token_model = ns.model('Token', {
    'access_token': fields.String(description='JWT access token'),
    'refresh_token': fields.String(description='JWT refresh token'),
    'user': fields.Raw(description='User data')
})


@ns.route('/register')
class Register(Resource):
    @ns.doc('register_user')
    @ns.expect(register_model)
    @ns.response(201, 'User created successfully')
    @ns.response(400, 'Validation error')
    @ns.response(409, 'Username or email already exists')
    def post(self):
        """Register a new user."""
        schema = UserRegisterSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        if User.query.filter_by(username=data['username']).first():
            return {'message': 'Username already exists'}, 409
        if User.query.filter_by(email=data['email']).first():
            return {'message': 'Email already exists'}, 409

        user = User(username=data['username'], email=data['email'])
        user.set_password(data['password'])
        db.session.add(user)
        db.session.commit()

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        user_data = UserSchema().dump(user)

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user_data
        }, 201


@ns.route('/login')
class Login(Resource):
    @ns.doc('login_user')
    @ns.expect(login_model)
    @ns.response(200, 'Login successful')
    @ns.response(401, 'Invalid credentials')
    def post(self):
        """Login and get JWT tokens."""
        schema = UserLoginSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            return {'message': 'Validation error', 'errors': err.messages}, 400

        user = User.query.filter_by(username=data['username']).first()
        if not user or not user.check_password(data['password']):
            return {'message': 'Invalid username or password'}, 401

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        user_data = UserSchema().dump(user)

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user_data
        }, 200
