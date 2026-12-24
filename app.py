import os
from flask import Flask, render_template, session
from flask_login import current_user
from config import Config
from extensions import csrf, db, login_manager
from models import AdminUser, User
from services.i18n import LANGUAGES, t


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        if not user_id:
            return None
        if user_id.startswith("admin:"):
            try:
                return db.session.get(AdminUser, int(user_id.split(":", 1)[1]))
            except (ValueError, TypeError):
                return None
        if user_id.startswith("user:"):
            try:
                return db.session.get(User, int(user_id.split(":", 1)[1]))
            except (ValueError, TypeError):
                return None
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    # Register blueprints
    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.profile import profile_bp
    from routes.schemes import schemes_bp
    from routes.recommendations import recommendations_bp
    from routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(schemes_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(admin_bp)

    # Global template context
    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "en")
        if lang not in LANGUAGES:
            lang = "en"
        is_admin = current_user.is_authenticated and isinstance(
            current_user._get_current_object(), AdminUser
        )
        is_citizen = current_user.is_authenticated and isinstance(
            current_user._get_current_object(), User
        )
        return {
            "current_lang": lang,
            "languages": LANGUAGES,
            "t": lambda key: t(key, lang),
            "is_admin": is_admin,
            "is_citizen": is_citizen,
        }

    # Custom Jinja filter for newline-to-list formatting
    @app.template_filter("split_lines")
    def split_lines_filter(value):
        if not value:
            return []
        return [line.strip() for line in str(value).splitlines() if line.strip()]

    # Error handlers
    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_e):
        return render_template("errors/500.html"), 500

    # CLI helper to initialize & seed DB
    @app.cli.command("init-db")
    def init_db_command():
        """Create tables and seed verified schemes & default admin."""
        from services.seed_service import seed_all

        db.create_all()
        counts = seed_all()
        print(f"Database initialized & seeded: {counts}")

    return app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)
