# import os
# import tempfile

# import pytest

# from app import create_app, db


# @pytest.fixture
# def client():
#     # Temporary DB for tests
#     db_fd, db_path = tempfile.mkstemp()
#     os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

#     app = create_app()
#     app.config["TESTING"] = True

#     with app.app_context():
#         db.create_all()

#     with app.test_client() as client:
#         yield client

#     os.close(db_fd)
#     os.remove(db_path)


# def test_healthcheck(client):
#     resp = client.get("/api/v1/healthcheck")
#     assert resp.status_code == 200
#     assert resp.get_json()["status"] == "ok"


# def test_create_and_get_student(client):
#     # Create
#     resp = client.post(
#         "/api/v1/students",
#         json={"name": "Alice", "email": "alice@example.com", "age": 20},
#     )
#     assert resp.status_code == 201
#     data = resp.get_json()
#     student_id = data["id"]

#     # Get by id
#     resp2 = client.get(f"/api/v1/students/{student_id}")
#     assert resp2.status_code == 200
#     assert resp2.get_json()["name"] == "Alice"


import os
import tempfile
import json
import logging

import pytest

# from app import create_app, db

# ---------------------------
#  Test fixtures
# ---------------------------

@pytest.fixture
def client():
    """
    Create a Flask test client with a temporary SQLite DB for isolation.
    Each test gets a fresh DB file which is removed afterwards.
    """
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    # point config to the temp sqlite file
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    from app import create_app, db

    app = create_app()
    app.config["TESTING"] = True

    # create tables
    with app.app_context():
        db.create_all()

    with app.test_client() as client:
        yield client

    # cleanup
    os.close(db_fd)
    try:
        os.remove(db_path)
    except OSError:
        pass


# ---------------------------
#  Helper utilities
# ---------------------------

def create_sample_student(client, name="Alice", email="alice@example.com", age=20):
    resp = client.post(
        "/api/v1/students",
        json={"name": name, "email": email, "age": age}
    )
    return resp


# ---------------------------
#  Tests
# ---------------------------

def test_healthcheck(client):
    resp = client.get("/api/v1/healthcheck")
    assert resp.status_code == 200
    j = resp.get_json()
    assert isinstance(j, dict)
    assert j.get("status") == "ok"
    assert j.get("version") == "v1"


def test_create_student_happy_path(client):
    resp = create_sample_student(client)
    assert resp.status_code == 201
    j = resp.get_json()
    # Check expected keys and types
    assert "id" in j and isinstance(j["id"], int)
    assert j["name"] == "Alice"
    assert j["email"] == "alice@example.com"
    assert j["age"] == 20


def test_create_student_missing_fields_returns_400(client):
    # missing email
    resp = client.post("/api/v1/students", json={"name": "Bob"})
    assert resp.status_code == 400
    j = resp.get_json()
    assert "error" in j

    # missing name
    resp2 = client.post("/api/v1/students", json={"email": "b@example.com"})
    assert resp2.status_code == 400
    assert "error" in resp2.get_json()


def test_create_student_duplicate_email_returns_error(client):
    resp1 = create_sample_student(client, name="A", email="dup@example.com")
    assert resp1.status_code == 201

    # attempt to create another student with same email
    resp2 = client.post("/api/v1/students", json={"name": "B", "email": "dup@example.com"})
    # SQLite + SQLAlchemy unique constraint may raise an IntegrityError that is not handled.
    # The application could return a 500 if not handled; best is to assert it's not 201.
    assert resp2.status_code != 201
    # Preferably your app handles this and returns 400 or 409; check for error response structure if implemented.
    if resp2.status_code in (400, 409):
        assert "error" in resp2.get_json()


def test_get_students_empty_then_non_empty(client):
    # initially empty
    resp = client.get("/api/v1/students")
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)
    assert len(resp.get_json()) == 0

    # create two students
    create_sample_student(client, name="S1", email="s1@example.com")
    create_sample_student(client, name="S2", email="s2@example.com")

    resp2 = client.get("/api/v1/students")
    assert resp2.status_code == 200
    j = resp2.get_json()
    assert isinstance(j, list)
    assert len(j) == 2
    # verify first item shape
    assert all(k in j[0] for k in ("id", "name", "email", "age"))


def test_get_student_by_id_found_and_not_found(client):
    # create student
    r = create_sample_student(client)
    sid = r.get_json()["id"]

    # found
    resp = client.get(f"/api/v1/students/{sid}")
    assert resp.status_code == 200
    assert resp.get_json()["id"] == sid

    # not found
    resp2 = client.get("/api/v1/students/9999")
    assert resp2.status_code == 404
    assert "error" in resp2.get_json()


def test_update_student_put_happy_path(client):
    # create
    r = create_sample_student(client)
    sid = r.get_json()["id"]

    # update name and age
    resp = client.put(f"/api/v1/students/{sid}", json={"name": "Alice2", "age": 30})
    assert resp.status_code == 200
    j = resp.get_json()
    assert j["id"] == sid
    assert j["name"] == "Alice2"
    assert j["age"] == 30


def test_update_nonexistent_student_returns_404(client):
    resp = client.put("/api/v1/students/9999", json={"name": "X"})
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_delete_student_happy_path(client):
    r = create_sample_student(client)
    sid = r.get_json()["id"]

    resp = client.delete(f"/api/v1/students/{sid}")
    assert resp.status_code == 200
    assert "message" in resp.get_json()

    # subsequent get should be 404
    resp2 = client.get(f"/api/v1/students/{sid}")
    assert resp2.status_code == 404


def test_delete_nonexistent_student_returns_404(client):
    resp = client.delete("/api/v1/students/9999")
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_partial_update_and_validation(client):
    # If your app supported PATCH, here you'd test PATCH.
    # For PUT we already tested full updates. This placeholder shows how you'd test partial updates.
    r = create_sample_student(client)
    sid = r.get_json()["id"]

    # try updating email to invalid payload (missing email type) — depends on app validation
    resp = client.put(f"/api/v1/students/{sid}", json={"email": "newemail"})
    # This will usually be allowed; assert 200 and returned email changed
    assert resp.status_code == 200
    assert resp.get_json()["email"] == "newemail"


def test_logging_on_bad_create_request(client, caplog):
    # caplog captures logging; this checks we log a warning for bad input
    caplog.set_level(logging.WARNING)
    resp = client.post("/api/v1/students", json={"name": "OnlyName"})
    assert resp.status_code == 400
    # ensure there's at least one warning in logs
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert any("missing name or email" in (rec.getMessage().lower()) for rec in warnings) or len(warnings) > 0
