"""Flask application factory."""
from flask import Flask
from flask_restx import Api

from app.config import config
from app.extensions import db, jwt, migrate, cache
from app.models import User, Post, Comment, Category


def create_app(config_name='default'):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)

    # Configure API with Swagger and JWT authorization
    authorizations = {
        'Bearer Auth': {
            'type': 'apiKey',
            'in': 'header',
            'name': 'Authorization',
            'description': 'JWT token: Bearer &lt;access_token&gt;'
        }
    }
    api = Api(
        app,
        version='1.0',
        title='Blogging Platform API',
        description='REST API for a blogging platform with authentication, posts, comments, and categories',
        doc='/api/docs',
        prefix='/api',
        authorizations=authorizations
    )

    # Register blueprints/namespaces
    from app.api.auth import ns as auth_ns
    from app.api.posts import ns as posts_ns
    from app.api.categories import ns as categories_ns
    from app.api.search import ns as search_ns

    api.add_namespace(auth_ns, path='/auth')
    api.add_namespace(posts_ns, path='/posts')
    api.add_namespace(categories_ns, path='/categories')
    api.add_namespace(search_ns, path='/search')

    # Create database tables
    with app.app_context():
        db.create_all()

    # Register error handlers
    register_error_handlers(app)

    return app


def register_error_handlers(app):
    """Register custom error handlers."""
    from flask import jsonify

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'message': 'Bad request', 'error': str(error)}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'message': 'Resource not found', 'error': str(error)}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'message': 'Internal server error', 'error': str(error)}), 500
