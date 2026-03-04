import os

from flasgger import Swagger
from flask import Flask, request
from flask_jwt_extended import verify_jwt_in_request

from app.config import Config
from app.errors import UnauthorizedError, register_error_handlers
from app.extensions import bcrypt, db, jwt, limiter
from app.routes import api
from app.security import enforce_https_in_production
from app.swagger_spec import OPENAPI_TEMPLATE


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)
    Swagger(app, template=OPENAPI_TEMPLATE)

    app.register_blueprint(api)

    @app.before_request
    def global_security_controls():
        enforce_https_in_production()

        if not request.path.startswith("/api"):
            return
        if request.path in {"/api/auth/register", "/api/auth/login"}:
            return
        verify_jwt_in_request(optional=True)
        if request.path.startswith("/api") and request.endpoint and request.endpoint.startswith("api"):
            # Route-level decorators still enforce role checks. This ensures auth by default.
            from flask_jwt_extended import get_jwt_identity

            if request.path != "/api/auth/register" and request.path != "/api/auth/login" and not get_jwt_identity():
                raise UnauthorizedError()

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
