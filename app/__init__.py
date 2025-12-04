import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from .config import Config

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    Config.apply_runtime_settings(app)

    # ----- Logging setup -----
    log_level = app.config.get("LOG_LEVEL", "INFO")
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    logger = logging.getLogger(__name__)
    logger.info("Starting student API application")

    # ----- Initialize extensions -----
    db.init_app(app)

    # ----- Register blueprints -----
    from .routes_v1 import api_v1

    app.register_blueprint(api_v1, url_prefix="/api/v1")

    # Simple healthcheck endpoint (outside blueprint if you want /healthcheck)
    @app.get("/healthcheck")
    def healthcheck_root():
        return {"status": "ok"}, 200

    return app