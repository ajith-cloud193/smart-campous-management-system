import tempfile

import pytest

from app import create_app
from app.extensions import db
from app.services.seed_service import seed_database


@pytest.fixture()
def app():
    tmp_uploads = tempfile.mkdtemp(prefix="smart_campus_uploads_")
    application = create_app("testing")
    application.config["UPLOAD_FOLDER"] = tmp_uploads
    with application.app_context():
        db.create_all()
        seed_database()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login_as(client, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.get_json()
    return res.get_json()["data"]["access_token"]


@pytest.fixture()
def admin_headers(client):
    token = login_as(client, "admin@smartcampus.edu", "Admin@1234")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def faculty_headers(client):
    token = login_as(client, "faculty@smartcampus.edu", "Faculty@1234")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def student_headers(client):
    token = login_as(client, "student@smartcampus.edu", "Student@1234")
    return {"Authorization": f"Bearer {token}"}
