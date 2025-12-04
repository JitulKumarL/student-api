# import os


# class Config:
#     # Required env vars – fail fast if not provided
#     DATABASE_URL = os.environ.get("DATABASE_URL")
#     if DATABASE_URL is None:
#         raise RuntimeError("DATABASE_URL environment variable is required")

#     SQLALCHEMY_DATABASE_URI = DATABASE_URL
#     SQLALCHEMY_TRACK_MODIFICATIONS = False

#     # General app config
#     ENV = os.environ.get("FLASK_ENV", "production")
#     DEBUG = ENV == "development"
#     LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

import os
from dotenv import load_dotenv

# Load .env in development (optional but convenient)
load_dotenv()


class Config:
    """
    Base Flask configuration.
    The DATABASE_URL is intentionally not materialized at import time so tests
    (and other tooling) can override it dynamically.
    """

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    ENV = os.environ.get("FLASK_ENV", "production")
    DEBUG = ENV == "development"

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    @staticmethod
    def apply_runtime_settings(app):
        database_url = os.environ.get("DATABASE_URL")
        if not database_url:
            raise RuntimeError("DATABASE_URL environment variable is required")
        app.config["SQLALCHEMY_DATABASE_URI"] = database_url
