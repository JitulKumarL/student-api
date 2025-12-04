# # tests/conftest.py
# import os, sys

# # Put project root (one level up from tests/) on sys.path
# ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# if ROOT not in sys.path:
#     sys.path.insert(0, ROOT)

# tests/conftest.py
import os
import tempfile
import sys

# ensure project root is importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest
from app import create_app, db

@pytest.fixture(scope="function")
def client():
    """
    Creates a Flask test client with a temporary SQLite DB.
    - Ensures isolation between tests.
    - Yields the test client for use in tests, then cleans up the DB file.
    """
    # create temp file DB
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)  # close file descriptor; SQLAlchemy will open it
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    app = create_app()
    app.config["TESTING"] = True

    # create DB tables
    with app.app_context():
        db.create_all()

    # create and yield test client
    with app.test_client() as client:
        yield client

    # teardown: remove DB file
    try:
        os.remove(db_path)
    except OSError:
        pass
