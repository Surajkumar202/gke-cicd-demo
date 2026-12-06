from app.main import create_app, db


def make_test_app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })
    with app.app_context():
        db.create_all()
    return app


def test_health_endpoint():
    app = make_test_app()
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_readiness_endpoint():
    app = make_test_app()
    response = app.test_client().get("/ready")
    assert response.status_code == 200


def test_employee_crud():
    app = make_test_app()
    client = app.test_client()

    created = client.post("/api/employees", json={
        "name": "Asha Rao",
        "department": "Engineering",
    })
    assert created.status_code == 201
    employee_id = created.get_json()["id"]

    listed = client.get("/api/employees")
    assert listed.status_code == 200
    assert len(listed.get_json()) == 1

    updated = client.put(f"/api/employees/{employee_id}", json={
        "department": "Platform Engineering",
    })
    assert updated.status_code == 200
    assert updated.get_json()["department"] == "Platform Engineering"

    deleted = client.delete(f"/api/employees/{employee_id}")
    assert deleted.status_code == 200
    assert client.get("/api/employees").get_json() == []


def test_employee_validation():
    app = make_test_app()
    response = app.test_client().post("/api/employees", json={"name": "Asha"})
    assert response.status_code == 400
