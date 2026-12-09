import fcntl
import os

from flask import Flask, render_template, session
from flask_compress import Compress
from sqlalchemy import text

from extensions import db

DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pestatiket.db"),
)


def _asset_version():
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "public", "css", "app.css"
    )
    try:
        return int(os.path.getmtime(path))
    except OSError:
        return 0


def _initialize_database():
    os.makedirs(os.path.dirname(os.path.abspath(DATABASE_PATH)), exist_ok=True)
    with open(f"{DATABASE_PATH}.init.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        import models

        db.create_all()
        from seed import ensure_seed

        ensure_seed()


def create_app():
    app = Flask(__name__, static_folder="public", static_url_path="/public")
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "rahasia2026")
    app.config["PROPAGATE_EXCEPTIONS"] = False
    os.makedirs(os.path.dirname(os.path.abspath(DATABASE_PATH)), exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DATABASE_PATH}"
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "connect_args": {"check_same_thread": False}
    }
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 31536000
    app.config["COMPRESS_MIMETYPES"] = [
        "text/html",
        "text/css",
        "text/javascript",
        "application/javascript",
        "application/json",
        "image/svg+xml",
    ]
    app.config["COMPRESS_MIN_SIZE"] = 500
    db.init_app(app)
    Compress(app)

    with app.app_context():
        _initialize_database()

    from route.dashboard import bp as dashboard_bp
    from route.public import bp as public_bp
    from route.system import bp as system_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(system_bp)

    app.jinja_env.globals["asset_version"] = _asset_version

    @app.context_processor
    def inject_role():
        role = session.get("role")
        return {"role": role, "console": role in ("promoter", "admin")}

    @app.route("/healthz")
    def healthz():
        db.session.execute(text("SELECT 1"))
        return "ok"

    @app.errorhandler(404)
    def not_found(e):
        return (
            render_template("error.html", code=404, message="Halaman tidak ditemukan."),
            404,
        )

    @app.errorhandler(403)
    def forbidden(e):
        return (
            render_template(
                "error.html", code=403, message="Kamu tidak punya akses ke area ini."
            ),
            403,
        )

    @app.errorhandler(500)
    def server_error(e):
        return (
            render_template(
                "error.html", code=500, message="Ada yang salah di sisi kami."
            ),
            500,
        )

    return app


app = create_app()
