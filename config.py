import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base config with settings common to all environments."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    DEBUG = False
    TESTING = False

    # WebSocket-related settings (used by app/sockets)
    WS_PING_INTERVAL = 25          # seconds between server->client pings
    WS_PING_TIMEOUT = 60           # seconds to wait for pong before dropping conn


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")  # must be set in prod env


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

def get_config(name: str | None = None):
    name = name or os.environ.get("FLASK_ENV", "development")
    return config_by_name.get(name, DevelopmentConfig)