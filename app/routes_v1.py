import logging
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from . import db
from .models import Student

logger = logging.getLogger(__name__)

api_v1 = Blueprint("api_v1", __name__)


@api_v1.get("/healthcheck")
def healthcheck():
    logger.debug("Healthcheck v1 called")
    return jsonify({"status": "ok", "version": "v1"}), 200


@api_v1.post("/students")
def create_student():
    data = request.get_json() or {}
    name = data.get("name")
    email = data.get("email")
    age = data.get("age")

    if not name or not email:
        logger.warning("Create student failed: missing name or email")
        return jsonify({"error": "name and email are required"}), 400

    student = Student(name=name, email=email, age=age)
    db.session.add(student)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        logger.warning("Create student failed: duplicate email=%s", email)
        return jsonify({"error": "Student with this email already exists"}), 409
    except Exception:
        db.session.rollback()
        logger.exception("Create student failed due to unexpected error")
        return jsonify({"error": "Failed to create student"}), 500

    logger.info("Created student id=%s", student.id)
    return jsonify(student.to_dict()), 201


@api_v1.get("/students")
def get_students():
    students = Student.query.all()
    return jsonify([s.to_dict() for s in students]), 200


@api_v1.get("/students/<int:student_id>")
def get_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        logger.info("Student not found id=%s", student_id)
        return jsonify({"error": "Student not found"}), 404
    return jsonify(student.to_dict()), 200


@api_v1.put("/students/<int:student_id>")
def update_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        logger.info("Student not found id=%s", student_id)
        return jsonify({"error": "Student not found"}), 404

    data = request.get_json() or {}
    if "name" in data:
        student.name = data["name"]
    if "email" in data:
        student.email = data["email"]
    if "age" in data:
        student.age = data["age"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        logger.warning(
            "Update student failed: duplicate email email=%s id=%s",
            data.get("email"),
            student_id,
        )
        return jsonify({"error": "Student with this email already exists"}), 409
    except Exception:
        db.session.rollback()
        logger.exception("Update student failed due to unexpected error")
        return jsonify({"error": "Failed to update student"}), 500
    logger.info("Updated student id=%s", student_id)
    return jsonify(student.to_dict()), 200


@api_v1.delete("/students/<int:student_id>")
def delete_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        logger.info("Student not found id=%s", student_id)
        return jsonify({"error": "Student not found"}), 404

    db.session.delete(student)
    db.session.commit()
    logger.info("Deleted student id=%s", student_id)
    return jsonify({"message": "Student deleted"}), 200