from flask import jsonify
from flask_jwt_extended.exceptions import JWTExtendedException
from werkzeug.exceptions import HTTPException


class APIError(Exception):
    def __init__(self, message, code, status_code, errors=None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.errors = errors or {}


class ValidationError(APIError):
    def __init__(self, message="Validation failed", errors=None):
        super().__init__(message, "VALIDATION_ERROR", 400, errors)


class UnauthorizedError(APIError):
    def __init__(self, message="Authentication required"):
        super().__init__(message, "UNAUTHORIZED", 401)


class ForbiddenError(APIError):
    def __init__(self, message="Insufficient permissions"):
        super().__init__(message, "FORBIDDEN", 403)


class NotFoundError(APIError):
    def __init__(self, message="Resource not found"):
        super().__init__(message, "NOT_FOUND", 404)


class ConflictError(APIError):
    def __init__(self, message="Resource conflict"):
        super().__init__(message, "CONFLICT", 409)


def error_response(status_code, message, code, errors=None):
    payload = {
        "status": "error",
        "message": message,
        "code": code,
        "errors": errors or {},
    }
    return jsonify(payload), status_code


def register_error_handlers(app):
    @app.errorhandler(APIError)
    def handle_api_error(err):
        return error_response(err.status_code, err.message, err.code, err.errors)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return error_response(err.code or 500, err.description, "INTERNAL_ERROR")

    @app.errorhandler(JWTExtendedException)
    def handle_jwt_error(err):
        return error_response(401, str(err), "UNAUTHORIZED")

    @app.errorhandler(429)
    def handle_limit(err):
        return error_response(429, "Rate limit exceeded", "RATE_LIMIT_EXCEEDED")

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        return error_response(500, str(err), "INTERNAL_ERROR")
