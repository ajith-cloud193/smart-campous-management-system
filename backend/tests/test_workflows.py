import io
from datetime import date


def test_admin_academic_crud_and_settings(client, admin_headers):
    dept_res = client.post(
        "/api/v1/departments",
        headers=admin_headers,
        json={"code": "BIO", "name": "Bioinformatics", "building": "Helix Hall", "head_name": "Dr. Mendel"},
    )
    assert dept_res.status_code == 201
    dept_id = dept_res.get_json()["data"]["id"]

    course_res = client.post(
        "/api/v1/courses",
        headers=admin_headers,
        json={"department_id": dept_id, "code": "BS-BIO", "name": "B.Sc Bioinformatics", "duration_semesters": 6, "total_credits": 120},
    )
    assert course_res.status_code == 201

    setting_res = client.put(
        "/api/v1/admin/settings",
        headers=admin_headers,
        json={"key": "campus_name", "value": "Aetheris Global Campus"},
    )
    assert setting_res.status_code == 200


def test_attendance_marking_editing_and_audit_trail(client, faculty_headers, student_headers, admin_headers):
    fac_dash = client.get("/api/v1/faculty/dashboard", headers=faculty_headers).get_json()["data"]
    subject_id = fac_dash["subjects"][0]["id"]
    roster = client.get(f"/api/v1/attendance/roster/{subject_id}", headers=faculty_headers).get_json()["data"]
    assert len(roster) >= 1

    today_str = date.today().isoformat()
    mark_res = client.post(
        "/api/v1/attendance/mark",
        headers=faculty_headers,
        json={
            "subject_id": subject_id,
            "date": today_str,
            "records": [{"student_id": roster[0]["student_id"], "status": "absent", "remarks": "Missed morning session"}],
        },
    )
    assert mark_res.status_code == 201
    att_id = mark_res.get_json()["data"][0]["id"]

    edit_res = client.put(
        f"/api/v1/attendance/{att_id}",
        headers=faculty_headers,
        json={"status": "excused", "remarks": "Medical note verified"},
    )
    assert edit_res.status_code == 200
    assert edit_res.get_json()["data"]["status"] == "excused"

    audits = client.get("/api/v1/admin/audit-logs?action=ATTENDANCE_EDITED", headers=admin_headers).get_json()["data"]
    assert any(a["entity_id"] == str(att_id) for a in audits)

    stu_summary = client.get("/api/v1/attendance/summary", headers=student_headers)
    assert stu_summary.status_code == 200
    assert stu_summary.get_json()["data"]["total_classes"] > 0


def test_assignment_submission_grading_marks_results_and_reports(client, faculty_headers, student_headers):
    fac_dash = client.get("/api/v1/faculty/dashboard", headers=faculty_headers).get_json()["data"]
    subject_id = fac_dash["subjects"][0]["id"]

    asg_res = client.post(
        "/api/v1/assignments",
        headers=faculty_headers,
        json={
            "subject_id": subject_id,
            "title": "Microservice Resilience Lab",
            "description": "Implement circuit breaker and retries.",
            "due_date": "2027-01-20T23:59:00",
            "max_marks": 100,
        },
    )
    assert asg_res.status_code == 201
    asg_id = asg_res.get_json()["data"]["id"]

    sub_res = client.post(
        f"/api/v1/assignments/{asg_id}/submit",
        headers=student_headers,
        data={
            "submission_text": "Attached complete implementation and test logs.",
            "file": (io.BytesIO(b"%PDF-1.4 test"), "solution.pdf"),
        },
        content_type="multipart/form-data",
    )
    assert sub_res.status_code == 201
    sub_id = sub_res.get_json()["data"]["id"]

    grade_res = client.put(
        f"/api/v1/assignments/submissions/{sub_id}/grade",
        headers=faculty_headers,
        json={"marks_obtained": 94, "feedback": "Excellent architecture"},
    )
    assert grade_res.status_code == 200
    assert grade_res.get_json()["data"]["status"] == "graded"

    # Marks entry & publish
    stu_dash = client.get("/api/v1/student/dashboard", headers=student_headers).get_json()["data"]
    stu_id = stu_dash["student"]["id"]
    mark_res = client.post(
        "/api/v1/marks",
        headers=faculty_headers,
        json={
            "student_id": stu_id,
            "subject_id": subject_id,
            "internal_marks": 29,
            "external_marks": 66,
            "max_marks": 100,
            "semester": 5,
        },
    )
    assert mark_res.status_code == 201
    assert mark_res.get_json()["data"]["grade"] == "A+"

    pub_res = client.post("/api/v1/results/publish", headers=faculty_headers, json={"semester": 5, "student_id": stu_id})
    assert pub_res.status_code == 200

    # PDF & Excel Reports
    pdf_acad = client.get("/api/v1/reports/academic/pdf", headers=student_headers)
    assert pdf_acad.status_code == 200
    assert pdf_acad.mimetype == "application/pdf"

    xlsx_att = client.get("/api/v1/reports/attendance/excel", headers=student_headers)
    assert xlsx_att.status_code == 200

    pdf_fee = client.get("/api/v1/reports/fees/pdf", headers=student_headers)
    assert pdf_fee.status_code == 200


def test_fees_leaves_announcements_messages_and_search(client, student_headers, faculty_headers, admin_headers):
    # Pay partial fee
    fees = client.get("/api/v1/fees", headers=student_headers).get_json()["data"]
    unpaid = [f for f in fees if f["balance"] > 0]
    assert len(unpaid) >= 1
    pay_res = client.post(
        f"/api/v1/fees/{unpaid[0]['id']}/pay",
        headers=student_headers,
        json={"amount": unpaid[0]["balance"], "payment_method": "card"},
    )
    assert pay_res.status_code == 201
    assert pay_res.get_json()["data"]["fee"]["status"] == "paid"

    # Submit and approve leave
    leave_res = client.post(
        "/api/v1/leaves",
        headers=student_headers,
        json={"leave_type": "medical", "start_date": "2027-02-01", "end_date": "2027-02-02", "reason": "Dental surgery recovery"},
    )
    assert leave_res.status_code == 201
    leave_id = leave_res.get_json()["data"]["id"]

    review_res = client.put(
        f"/api/v1/leaves/{leave_id}/review",
        headers=faculty_headers,
        json={"status": "approved", "review_remarks": "Get well soon"},
    )
    assert review_res.status_code == 200
    assert review_res.get_json()["data"]["status"] == "approved"

    # Announcement + Global Search
    ann_res = client.post(
        "/api/v1/announcements",
        headers=admin_headers,
        json={"title": "Quantum Hackathon 2027", "content": "Register your team by Friday.", "priority": "high", "target_role": "all"},
    )
    assert ann_res.status_code == 201

    search = client.get("/api/v1/search?q=Quantum", headers=student_headers)
    assert search.status_code == 200
    assert len(search.get_json()["data"]["results"]) >= 1
