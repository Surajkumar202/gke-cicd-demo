import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app


def test_health_endpoint():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_get_employees_endpoint():
    response = app.test_client().get("/api/employees")
    assert response.status_code == 200

    employees = response.get_json()
    assert len(employees) == 3
    assert employees[0]["name"] == "Asha Rao"
    assert {"id", "name", "department", "status"} <= employees[0].keys()
