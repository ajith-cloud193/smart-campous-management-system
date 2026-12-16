import os

from dotenv import load_dotenv
from flask import jsonify
from flask_jwt_extended import decode_token
from flask_socketio import join_room

from app.config import CONFIG_MAP
from app.extensions import cors, db, jwt, limiter, mail, migrate, socketio
from app.routes.academics import academics_bp
from app.routes.admin import admin_bp
from app.routes.assignments import assignments_bp
from app.routes.attendance import attendance_bp
from app.routes.auth import auth_bp
from app.routes.examinations import exams_bp
from app.routes.operations import operations_bp
from app.routes.portal import portal_bp
from app.utils.responses import error_response


def create_app(config_name: str | None = None):
    """Create and configure the Flask application instance."""
    load_dotenv()
    env_name = config_name or os.getenv("FLASK_ENV", "development")
    cfg = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])

    app = Flask(__name__) if False else _build_flask_app(cfg)
    return app


def _build_flask_app(cfg):
    from flask import Flask

    app = Flask(__name__)
    app.config.from_object(cfg)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}}, supports_credentials=True)
    mail.init_app(app)
    limiter.init_app(app)
    socketio.init_app(app, cors_allowed_origins=app.config["CORS_ORIGINS"])

    # Ensure models are imported for SQLAlchemy metadata / Flask-Migrate
    with app.app_context():
        from app import models  # noqa: F401

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(academics_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(assignments_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(operations_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(portal_bp)

    _register_error_handlers(app)
    _register_jwt_handlers()
    _register_socket_handlers()
    _register_cli_commands(app)

    @app.route("/")
    def index():
        return jsonify({"name": "Smart Campus Management System API", "docs": "/api/v1/docs", "health": "/api/v1/health"})

    return app


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(_err):
        return error_response("Resource not found", 404)

    @app.errorhandler(405)
    def method_not_allowed(_err):
        return error_response("Method not allowed", 405)

    @app.errorhandler(413)
    def file_too_large(_err):
        return error_response("Uploaded file exceeds maximum allowed size", 413)

    @app.errorhandler(429)
    def rate_limited(_err):
        return error_response("Too many requests. Please slow down and try again shortly.", 429)

    @app.errorhandler(500)
    def internal_error(_err):
        db.session.rollback()
        return error_response("An unexpected server error occurred", 500)


def _register_jwt_handlers():
    @jwt.unauthorized_loader
    def missing_token(_reason):
        return error_response("Authentication token is required", 401)

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        return error_response("Invalid authentication token", 401)

    @jwt.expired_token_loader
    def expired_token(_jwt_header, _jwt_payload):
        return error_response("Authentication token has expired", 401)


def _register_socket_handlers():
    @socketio.on("authenticate")
    def handle_socket_auth(data):
        token = (data or {}).get("token")
        if not token:
            return
        try:
            decoded = decode_token(token)
            user_id = decoded.get("sub")
            if user_id:
                join_room(f"user_{user_id}")
        except Exception:
            pass


def _register_cli_commands(app):
    @app.cli.command("init-db")
    def init_db_command():
        """Create database tables if migrations are not yet applied."""
        db.create_all()
        print("Database tables initialized.")

    @app.cli.command("seed")
    def seed_command():
        """Seed development and demo accounts."""
        from app.services.seed_service import seed_database

        db.create_all()
        result = seed_database()
        print(result["message"])
