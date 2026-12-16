import io


def test_health_and_openapi(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.get_json()["database"] is True

    spec = client.get("/api/v1/openapi.json")
    assert spec.status_code == 200
    assert "/auth/login" in spec.get_json()["paths"]


def test_student_registration_verify_login_and_password_reset(client):
    catalog = client.get("/api/v1/catalog").get_json()["data"]
    dept_id = catalog["departments"][0]["id"]
    course_id = catalog["courses"][0]["id"]

    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new.student@smartcampus.edu",
            "password": "Password@123",
            "full_name": "Jordan Blake",
            "role": "student",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 5,
        },
    )
    assert reg.status_code == 201
    v_token = reg.get_json()["data"]["verification_token"]

    verify = client.post("/api/v1/auth/verify-email", json={"token": v_token})
    assert verify.status_code == 200
    assert verify.get_json()["data"]["user"]["is_email_verified"] is True

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "new.student@smartcampus.edu", "password": "Password@123"},
    )
    assert login.status_code == 200
    tokens = login.get_json()["data"]
    assert "access_token" in tokens

    forgot = client.post("/api/v1/auth/forgot-password", json={"email": "new.student@smartcampus.edu"})
    assert forgot.status_code == 200
    reset_token = forgot.get_json()["data"]["reset_token"]

    reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "NewPassword@456"},
    )
    assert reset.status_code == 200

    login_new = client.post(
        "/api/v1/auth/login",
        json={"email": "new.student@smartcampus.edu", "password": "NewPassword@456"},
    )
    assert login_new.status_code == 200


def test_faculty_registration_requires_admin_approval(client, admin_headers):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new.prof@smartcampus.edu",
            "password": "Password@123",
            "full_name": "Dr. Clara Oswald",
            "role": "faculty",
            "designation": "Professor",
        },
    )
    assert reg.status_code == 201
    assert reg.get_json()["data"]["requires_approval"] is True
    user_id = reg.get_json()["data"]["user"]["id"]

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": "new.prof@smartcampus.edu", "password": "Password@123"},
    )
    assert blocked.status_code == 403

    approve = client.put(
        f"/api/v1/admin/users/{user_id}/approve",
        headers=admin_headers,
        json={"is_approved": True},
    )
    assert approve.status_code == 200

    allowed = client.post(
        "/api/v1/auth/login",
        json={"email": "new.prof@smartcampus.edu", "password": "Password@123"},
    )
    assert allowed.status_code == 200


def test_rbac_enforcement_and_avatar_upload(client, student_headers, faculty_headers, admin_headers):
    # Unauthenticated blocked
    assert client.get("/api/v1/admin/dashboard").status_code == 401
    # Student cannot access admin or faculty dashboards
    assert client.get("/api/v1/admin/dashboard", headers=student_headers).status_code == 403
    assert client.get("/api/v1/faculty/dashboard", headers=student_headers).status_code == 403
    # Faculty cannot access admin dashboard
    assert client.get("/api/v1/admin/dashboard", headers=faculty_headers).status_code == 403
    # Admin can access admin dashboard
    assert client.get("/api/v1/admin/dashboard", headers=admin_headers).status_code == 200

    # Student avatar upload
    res = client.post(
        "/api/v1/auth/avatar",
        headers=student_headers,
        data={"file": (io.BytesIO(b"fake-png-bytes"), "avatar.png")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    assert res.get_json()["data"]["avatar_url"].startswith("/api/v1/files/avatars/")
