from app.extensions import db
from app.models.assessment import Mark, Result
from app.models.base import utc_now
from app.models.user import Student


def compute_grade(percentage: float) -> tuple[str, float]:
    """Convert percentage score to letter grade and 10-point grade points."""
    if percentage >= 90:
        return "A+", 10.0
    if percentage >= 80:
        return "A", 9.0
    if percentage >= 70:
        return "B+", 8.0
    if percentage >= 60:
        return "B", 7.0
    if percentage >= 50:
        return "C", 6.0
    if percentage >= 40:
        return "D", 5.0
    return "F", 0.0


def recalculate_student_gpa(student_id: int, semester: int | None = None, publish: bool = False) -> Result | None:
    """Recalculate SGPA for a semester and update overall student CGPA."""
    student = db.session.get(Student, student_id)
    if not student:
        return None

    all_marks = Mark.query.filter_by(student_id=student_id).all()
    if not all_marks:
        return None

    target_sem = semester or student.semester
    sem_marks = [m for m in all_marks if m.semester == target_sem]

    total_credits = 0
    weighted_points = 0.0
    has_fail = False
    for m in sem_marks:
        credits = m.subject.credits if m.subject else 4
        total_credits += credits
        weighted_points += m.grade_points * credits
        if m.grade == "F":
            has_fail = True

    sgpa = round(weighted_points / total_credits, 2) if total_credits > 0 else 0.0

    # Cumulative CGPA across all recorded semesters
    all_credits = 0
    all_weighted = 0.0
    for m in all_marks:
        credits = m.subject.credits if m.subject else 4
        all_credits += credits
        all_weighted += m.grade_points * credits
    cgpa = round(all_weighted / all_credits, 2) if all_credits > 0 else 0.0

    student.cgpa = cgpa

    result = Result.query.filter_by(student_id=student_id, semester=target_sem).first()
    if not result:
        result = Result(student_id=student_id, semester=target_sem)
        db.session.add(result)

    result.sgpa = sgpa
    result.cgpa = cgpa
    result.total_credits = total_credits
    result.status = "FAIL" if has_fail else "PASS"
    if publish:
        result.is_published = True
        result.published_at = utc_now()
        for m in sem_marks:
            m.is_published = True

    return result
