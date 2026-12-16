from datetime import date, datetime, timedelta

from app.extensions import db
from app.models.academic import (
    Course,
    CourseMaterial,
    Department,
    Enrollment,
    Subject,
    SystemSetting,
    Timetable,
)
from app.models.assessment import Assignment, Attendance, Examination, Mark, Submission
from app.models.base import utc_now
from app.models.operations import Announcement, CommunicationMessage, Fee, LeaveRequest, Payment
from app.models.user import Administrator, Faculty, Student, User
from app.services.gpa_service import compute_grade, recalculate_student_gpa
from app.services.notification_service import create_notification


def seed_database() -> dict:
    """Populate realistic development & demo data idempotently."""
    if User.query.filter_by(email="admin@smartcampus.edu").first():
        return {"seeded": False, "message": "Database already contains demo data."}

    # 1. System Settings
    settings = [
        SystemSetting(key="campus_name", value="Aetheris Smart Campus", category="general", description="Official institution display name"),
        SystemSetting(key="academic_year", value="2026-2027", category="academic", description="Active academic year"),
        SystemSetting(key="min_attendance_threshold", value="75", category="academic", description="Minimum required attendance percentage"),
        SystemSetting(key="auto_approve_students", value="true", category="security", description="Auto-approve student registrations"),
        SystemSetting(key="enable_3d_campus", value="true", category="ui", description="Enable interactive 3D campus scenes by default"),
    ]
    db.session.add_all(settings)

    # 2. Departments
    cse = Department(code="CSE", name="Computer Science & Engineering", building="Quantum Block A", head_name="Dr. Elena Vance", description="AI, Distributed Systems, Cloud & Cybersecurity")
    ece = Department(code="ECE", name="Electronics & Communication", building="Photonics Block B", head_name="Dr. Marcus Sterling", description="VLSI, Robotics, Embedded & IoT Systems")
    mba = Department(code="MGT", name="Technology Management", building="Horizon Center C", head_name="Dr. Sophia Chen", description="FinTech, Operations & Digital Strategy")
    db.session.add_all([cse, ece, mba])
    db.session.flush()

    # 3. Courses
    btech_cs = Course(department_id=cse.id, code="BTECH-CS", name="B.Tech in Computer Science", duration_semesters=8, total_credits=160, description="Flagship undergraduate engineering program")
    btech_ai = Course(department_id=cse.id, code="BTECH-AI", name="B.Tech in Artificial Intelligence", duration_semesters=8, total_credits=160, description="Machine Learning & Cognitive Computing")
    btech_ec = Course(department_id=ece.id, code="BTECH-EC", name="B.Tech in Robotics & IoT", duration_semesters=8, total_credits=160, description="Smart hardware & autonomous systems")
    mba_tech = Course(department_id=mba.id, code="MBA-TECH", name="MBA in Tech Leadership", duration_semesters=4, total_credits=80, description="Executive technology management")
    db.session.add_all([btech_cs, btech_ai, btech_ec, mba_tech])
    db.session.flush()

    # 4. Demo Users (Admin, Faculty, Students)
    admin_user = User(
        email="admin@smartcampus.edu",
        full_name="Dr. Evelyn Harper",
        phone="+1-555-0100",
        role="admin",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    admin_user.set_password("Admin@1234")
    db.session.add(admin_user)
    db.session.flush()
    db.session.add(Administrator(user_id=admin_user.id, admin_code="ADM-001", title="Director of Campus Operations", access_level="super_admin"))

    fac1_user = User(
        email="faculty@smartcampus.edu",
        full_name="Prof. Julian Mercer",
        phone="+1-555-0142",
        role="faculty",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    fac1_user.set_password("Faculty@1234")
    fac2_user = User(
        email="aria.lin@smartcampus.edu",
        full_name="Dr. Aria Lin",
        phone="+1-555-0148",
        role="faculty",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    fac2_user.set_password("Faculty@1234")
    fac_pending_user = User(
        email="pending.faculty@smartcampus.edu",
        full_name="Dr. Liam Vance",
        phone="+1-555-0199",
        role="faculty",
        is_active=True,
        is_approved=False,
        is_email_verified=True,
    )
    fac_pending_user.set_password("Faculty@1234")
    db.session.add_all([fac1_user, fac2_user, fac_pending_user])
    db.session.flush()

    fac1 = Faculty(user_id=fac1_user.id, employee_code="FAC-101", department_id=cse.id, designation="Associate Professor", qualification="Ph.D. Distributed Systems", specialization="Cloud Architecture & DevOps", office_room="QA-402")
    fac2 = Faculty(user_id=fac2_user.id, employee_code="FAC-102", department_id=cse.id, designation="Professor", qualification="Ph.D. Machine Learning", specialization="Deep Learning & Computer Vision", office_room="QA-408")
    fac_pending = Faculty(user_id=fac_pending_user.id, employee_code="FAC-103", department_id=ece.id, designation="Assistant Professor", qualification="Ph.D. Robotics", specialization="Autonomous Drones", office_room="PB-201")
    db.session.add_all([fac1, fac2, fac_pending])
    db.session.flush()

    stu1_user = User(
        email="student@smartcampus.edu",
        full_name="Alex Rivera",
        phone="+1-555-0211",
        role="student",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    stu1_user.set_password("Student@1234")
    stu2_user = User(
        email="maya.patel@smartcampus.edu",
        full_name="Maya Patel",
        phone="+1-555-0212",
        role="student",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    stu2_user.set_password("Student@1234")
    stu3_user = User(
        email="noah.kim@smartcampus.edu",
        full_name="Noah Kim",
        phone="+1-555-0213",
        role="student",
        is_active=True,
        is_approved=True,
        is_email_verified=True,
    )
    stu3_user.set_password("Student@1234")
    db.session.add_all([stu1_user, stu2_user, stu3_user])
    db.session.flush()

    stu1 = Student(user_id=stu1_user.id, student_code="STU-2026-001", department_id=cse.id, course_id=btech_cs.id, semester=5, section="A", batch_year=2024, address="742 Innovation Way", guardian_name="Carlos Rivera", guardian_phone="+1-555-0911")
    stu2 = Student(user_id=stu2_user.id, student_code="STU-2026-002", department_id=cse.id, course_id=btech_cs.id, semester=5, section="A", batch_year=2024, address="118 Campus Commons", guardian_name="Priya Patel", guardian_phone="+1-555-0912")
    stu3 = Student(user_id=stu3_user.id, student_code="STU-2026-003", department_id=ece.id, course_id=btech_ec.id, semester=5, section="B", batch_year=2024, address="45 Robotics Ave", guardian_name="Min-Jun Kim", guardian_phone="+1-555-0913")
    db.session.add_all([stu1, stu2, stu3])
    db.session.flush()

    # 5. Subjects
    subj1 = Subject(course_id=btech_cs.id, faculty_id=fac1.id, code="CS501", name="Distributed Cloud Systems", semester=5, credits=4, description="Consensus, microservices, fault tolerance, and Kubernetes.")
    subj2 = Subject(course_id=btech_cs.id, faculty_id=fac2.id, code="CS502", name="Applied Machine Learning", semester=5, credits=4, description="Supervised/unsupervised learning, neural nets, and MLOps.")
    subj3 = Subject(course_id=btech_cs.id, faculty_id=fac1.id, code="CS503", name="Cybersecurity & Zero Trust", semester=5, credits=3, description="Applied cryptography, IAM, and threat modeling.")
    subj4 = Subject(course_id=btech_ec.id, faculty_id=fac2.id, code="EC501", name="Autonomous IoT Edge Systems", semester=5, credits=4, description="Real-time telemetry and embedded AI.")
    db.session.add_all([subj1, subj2, subj3, subj4])
    db.session.flush()

    # 6. Enrollments
    for stu in (stu1, stu2):
        for subj in (subj1, subj2, subj3):
            db.session.add(Enrollment(student_id=stu.id, subject_id=subj.id))
    db.session.add(Enrollment(student_id=stu3.id, subject_id=subj4.id))
    db.session.add(Enrollment(student_id=stu3.id, subject_id=subj1.id))

    # 7. Timetables
    slots = [
        Timetable(subject_id=subj1.id, faculty_id=fac1.id, day_of_week="Monday", start_time="09:00", end_time="10:30", room_number="QA-301", section="A", semester=5),
        Timetable(subject_id=subj2.id, faculty_id=fac2.id, day_of_week="Tuesday", start_time="10:45", end_time="12:15", room_number="QA-Lab-2", section="A", semester=5),
        Timetable(subject_id=subj3.id, faculty_id=fac1.id, day_of_week="Wednesday", start_time="13:30", end_time="15:00", room_number="QA-204", section="A", semester=5),
        Timetable(subject_id=subj1.id, faculty_id=fac1.id, day_of_week="Thursday", start_time="09:00", end_time="10:30", room_number="QA-301", section="A", semester=5),
        Timetable(subject_id=subj2.id, faculty_id=fac2.id, day_of_week="Friday", start_time="11:00", end_time="12:30", room_number="QA-Lab-2", section="A", semester=5),
    ]
    db.session.add_all(slots)

    # 8. Course Materials
    db.session.add_all([
        CourseMaterial(subject_id=subj1.id, faculty_id=fac1.id, title="Raft Consensus & Replication Slides", description="Week 4 distributed consensus lecture deck", material_type="slides", file_url="https://example.org/cs501-raft.pdf", file_name="CS501_Raft_Consensus.pdf"),
        CourseMaterial(subject_id=subj2.id, faculty_id=fac2.id, title="Transformer Architecture Lab Guide", description="PyTorch attention notebook & dataset notes", material_type="lab_manual", file_url="https://example.org/cs502-transformers.pdf", file_name="CS502_Transformers_Lab.pdf"),
    ])

    # 9. Attendance history (last 6 days)
    today = date.today()
    for day_offset in range(1, 7):
        d = today - timedelta(days=day_offset)
        for stu in (stu1, stu2):
            db.session.add(Attendance(student_id=stu.id, subject_id=subj1.id, date=d, status="present" if day_offset != 3 or stu.id != stu1.id else "absent", marked_by_user_id=fac1_user.id))
            db.session.add(Attendance(student_id=stu.id, subject_id=subj2.id, date=d, status="present", marked_by_user_id=fac2_user.id))
            db.session.add(Attendance(student_id=stu.id, subject_id=subj3.id, date=d, status="late" if day_offset == 2 and stu.id == stu1.id else "present", marked_by_user_id=fac1_user.id))

    # 10. Assignments & Submissions
    asg1 = Assignment(subject_id=subj1.id, faculty_id=fac1.id, title="Design a Fault-Tolerant Key-Value Store", description="Implement Raft leader election and log replication with unit tests.", due_date=utc_now() + timedelta(days=5), max_marks=100.0)
    asg2 = Assignment(subject_id=subj2.id, faculty_id=fac2.id, title="Campus Energy Forecasting Model", description="Train an LSTM/XGBoost pipeline on smart grid telemetry.", due_date=utc_now() + timedelta(days=9), max_marks=100.0)
    asg3 = Assignment(subject_id=subj3.id, faculty_id=fac1.id, title="Zero-Trust JWT Threat Model", description="Document token lifecycle, rotation, and RBAC enforcement.", due_date=utc_now() - timedelta(days=2), max_marks=50.0)
    db.session.add_all([asg1, asg2, asg3])
    db.session.flush()

    db.session.add(Submission(assignment_id=asg3.id, student_id=stu1.id, submission_text="Completed STRIDE threat model and JWT rotation diagram.", marks_obtained=47.0, feedback="Thorough analysis and crisp mitigation matrix.", status="graded"))
    db.session.add(Submission(assignment_id=asg1.id, student_id=stu2.id, submission_text="Implemented Raft state machine in Python.", status="submitted"))

    # 11. Examinations, Marks & Published Results
    ex1 = Examination(subject_id=subj1.id, title="CS501 End-Semester Theory", exam_type="final", exam_date=today + timedelta(days=14), start_time="09:30", end_time="12:30", venue="Quantum Auditorium", max_marks=100.0, semester=5)
    ex2 = Examination(subject_id=subj2.id, title="CS502 Applied ML Assessment", exam_type="final", exam_date=today + timedelta(days=18), start_time="09:30", end_time="12:30", venue="Innovation Hall 2", max_marks=100.0, semester=5)
    db.session.add_all([ex1, ex2])
    db.session.flush()

    mark_entries = [
        (stu1.id, subj1.id, 4, 27, 64),
        (stu1.id, subj2.id, 4, 29, 66),
        (stu1.id, subj3.id, 4, 25, 58),
        (stu1.id, subj1.id, 5, 28, 63),
        (stu1.id, subj2.id, 5, 28, 65),
        (stu2.id, subj1.id, 5, 26, 60),
        (stu2.id, subj2.id, 5, 29, 67),
    ]
    for sid, subid, sem, internal_m, external_m in mark_entries:
        total = internal_m + external_m
        grade, gp = compute_grade(total)
        db.session.add(Mark(student_id=sid, subject_id=subid, semester=sem, internal_marks=internal_m, external_marks=external_m, total_marks=total, max_marks=100.0, grade=grade, grade_points=gp, is_published=True, entered_by_user_id=fac1_user.id))
    db.session.flush()
    recalculate_student_gpa(stu1.id, semester=4, publish=True)
    recalculate_student_gpa(stu1.id, semester=5, publish=True)
    recalculate_student_gpa(stu2.id, semester=5, publish=True)

    # 12. Fees & Payments
    fee1 = Fee(student_id=stu1.id, title="Semester 5 Tuition & Smart Lab Fee", semester=5, amount=4200.0, paid_amount=4200.0, due_date=today - timedelta(days=20), status="paid")
    fee2 = Fee(student_id=stu1.id, title="Annual Innovation & Cloud Credit Fee", semester=5, amount=650.0, paid_amount=200.0, due_date=today + timedelta(days=12), status="partial")
    fee3 = Fee(student_id=stu2.id, title="Semester 5 Tuition & Smart Lab Fee", semester=5, amount=4200.0, paid_amount=0.0, due_date=today + timedelta(days=10), status="pending")
    db.session.add_all([fee1, fee2, fee3])
    db.session.flush()
    db.session.add(Payment(fee_id=fee1.id, amount=4200.0, payment_method="online", transaction_ref="TXN-SEED-9001", recorded_by_user_id=stu1_user.id))
    db.session.add(Payment(fee_id=fee2.id, amount=200.0, payment_method="card", transaction_ref="TXN-SEED-9002", recorded_by_user_id=stu1_user.id))

    # 13. Leave Requests
    db.session.add_all([
        LeaveRequest(student_id=stu1.id, leave_type="academic", start_date=today + timedelta(days=4), end_date=today + timedelta(days=5), reason="Attending IEEE Cloud Systems Hackathon as campus finalist.", status="pending"),
        LeaveRequest(student_id=stu2.id, leave_type="medical", start_date=today - timedelta(days=5), end_date=today - timedelta(days=4), reason="Seasonal fever recovery with medical certificate.", status="approved", reviewed_by_user_id=fac1_user.id, review_remarks="Approved. Notes shared.", reviewed_at=utc_now()),
    ])

    # 14. Announcements & Messages & Notifications
    db.session.add_all([
        Announcement(title="Smart Campus 3D Digital Twin v2.0 Live", content="Explore Quantum Block A, Photonics Block B, and Horizon Center in the interactive 3D campus navigator.", category="system", priority="high", target_role="all", author_user_id=admin_user.id, is_pinned=True),
        Announcement(title="End-Semester Examination Schedule Published", content="Check your examination hall assignments and timings in the Examinations tab. Bring your digital Student ID.", category="academic", priority="urgent", target_role="student", author_user_id=admin_user.id, is_pinned=True),
        Announcement(title="Faculty Research Grant Submissions Open", content="Submit AI & Sustainability lab proposals before the end of the month.", category="research", priority="normal", target_role="faculty", author_user_id=admin_user.id, is_pinned=False),
    ])

    db.session.add(CommunicationMessage(sender_user_id=fac1_user.id, recipient_user_id=stu1_user.id, subject_line="CS501 Raft Project Office Hours", body="Hi Alex, feel free to drop by QA-402 Thursday 3 PM if you want feedback on your Raft leader election test suite."))

    create_notification(stu1_user.id, "Welcome to Smart Campus", "Your Semester 5 dashboard, timetable, and 3D campus portal are ready.", notification_type="info", link="/student")
    create_notification(fac1_user.id, "New Hackathon Leave Request", "Alex Rivera submitted an academic leave request for review.", notification_type="leave", link="/faculty/leaves")
    create_notification(admin_user.id, "Faculty Approval Pending", "Dr. Liam Vance awaits account approval in User Management.", notification_type="approval", link="/admin/users")

    db.session.commit()
    return {"seeded": True, "message": "Demo data seeded successfully."}
