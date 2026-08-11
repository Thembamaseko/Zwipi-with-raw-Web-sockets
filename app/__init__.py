from flask import Flask
from flask_sock import Sock

from config import get_config

# Extension instances created at module level, initialized in create_app()
sock = Sock()


def create_app(config_name: str | None = None) -> Flask:
    """Application factory.

    Usage:
        from app import create_app
        app = create_app("development")
    """
    app = Flask(__name__)

    config_class = get_config(config_name)
    app.config.from_object(config_class)

    # --- init extensions ---
    sock.init_app(app)

    # --- register blueprints ---
    from app.routes import main_bp
    app.register_blueprint(main_bp)

    # --- register websocket routes ---
    # Importing this module attaches @sock.route handlers to `sock`.
    from app.sockets import game_ws  # noqa: F401

    return app