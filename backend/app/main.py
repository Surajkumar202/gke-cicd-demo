import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

db = SQLAlchemy()


class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Active")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "department": self.department,
            "status": self.status,
        }


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://employee_user:change-me@localhost:5432/employee_db",
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    @app.get("/health")
    def health():
        return jsonify({"status": "healthy"}), 200

    @app.get("/ready")
    def ready():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ready", "database": "connected"}), 200
        except Exception:
            db.session.rollback()
            return jsonify({"status": "not ready", "database": "unavailable"}), 503

    @app.get("/api/employees")
    def list_employees():
        employees = Employee.query.order_by(Employee.id).all()
        return jsonify([employee.to_dict() for employee in employees]), 200

    @app.post("/api/employees")
    def create_employee():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        department = str(data.get("department", "")).strip()
        status = str(data.get("status", "Active")).strip()

        if not name or not department:
            return jsonify({"error": "name and department are required"}), 400

        employee = Employee(name=name, department=department, status=status or "Active")
        db.session.add(employee)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "could not create employee"}), 400
        return jsonify(employee.to_dict()), 201

    @app.put("/api/employees/<int:employee_id>")
    def update_employee(employee_id):
        employee = db.session.get(Employee, employee_id)
        if employee is None:
            return jsonify({"error": "employee not found"}), 404

        data = request.get_json(silent=True) or {}
        if "name" in data:
            employee.name = str(data["name"]).strip()
        if "department" in data:
            employee.department = str(data["department"]).strip()
        if "status" in data:
            employee.status = str(data["status"]).strip()

        if not employee.name or not employee.department:
            return jsonify({"error": "name and department cannot be empty"}), 400

        db.session.commit()
        return jsonify(employee.to_dict()), 200

    @app.delete("/api/employees/<int:employee_id>")
    def delete_employee(employee_id):
        employee = db.session.get(Employee, employee_id)
        if employee is None:
            return jsonify({"error": "employee not found"}), 404
        db.session.delete(employee)
        db.session.commit()
        return jsonify({"message": "employee deleted"}), 200

    # Educational bootstrap: create the table if it does not exist.
    # Use Alembic migrations instead of create_all for production schema changes.
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000)
