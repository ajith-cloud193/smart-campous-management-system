# Smart Campus Management System — REST API Documentation

Base URL: `/api/v1`
Interactive Swagger UI: `GET /api/v1/docs`
OpenAPI 3.0 Spec: `GET /api/v1/openapi.json`

All protected endpoints require header:
`Authorization: Bearer <access_token>`

## Standard Response Envelope
```json
{
  "success": true,
  "message": "Success",
  "data": {},
  "meta": { "page": 1, "per_page": 20, "total": 1, "total_pages": 1 }
}
```

## Endpoints Summary

### Authentication & Profile (`/api/v1/auth`)
- `POST /auth/register` — Register student or faculty (faculty marked pending approval)
- `POST /auth/login` — Authenticate and receive JWT `access_token` + `refresh_token`
- `POST /auth/refresh` — Refresh JWT access token
- `POST /auth/logout` — Record logout audit event
- `POST /auth/verify-email` — Verify email with token
- `POST /auth/forgot-password` — Request one-time password reset token
- `POST /auth/reset-password` — Reset password using token
- `POST /auth/change-password` — Change password while authenticated
- `GET /auth/me` & `PUT /auth/me` — Fetch or update user profile & theme/motion preferences
- `POST /auth/avatar` — Upload profile photo (`multipart/form-data`)

### Portals & Global Utilities
- `GET /health` — Database & API health check
- `GET /catalog` — Public departments & courses catalog
- `GET /student/dashboard` — Student KPIs, results trend, marks, exams, notices, timetable
- `GET /faculty/dashboard` — Faculty KPIs, subject performance, assigned classes, timetable
- `GET /admin/dashboard` — Executive KPIs, department analytics, attendance trend, recent audits
- `GET /search?q=...` — Global search across departments, courses, subjects, announcements, students

### Academic Structure
- `GET|POST /departments`, `PUT|DELETE /departments/{id}` (Admin write)
- `GET|POST /courses`, `PUT|DELETE /courses/{id}` (Admin write)
- `GET|POST /subjects`, `PUT|DELETE /subjects/{id}`
- `POST /enrollments` (Admin)
- `GET|POST /timetables`, `DELETE /timetables/{id}`
- `GET|POST /materials`, `DELETE /materials/{id}`

### Attendance, Assignments & Examinations
- `GET /attendance`, `GET /attendance/summary`, `GET /attendance/roster/{subject_id}`
- `POST /attendance/mark` — Batch mark/edit attendance (creates `ATTENDANCE_EDITED` audit entries)
- `PUT /attendance/{id}` — Edit single attendance record with audit trail
- `GET|POST /assignments`, `POST /assignments/{id}/submit`, `GET /assignments/{id}/submissions`, `PUT /assignments/submissions/{id}/grade`
- `GET|POST /examinations`, `DELETE /examinations/{id}`
- `GET|POST /marks`, `GET /results`, `POST /results/publish`

### Operations, Governance & Reports
- `GET|POST /fees`, `POST /fees/{id}/pay`
- `GET|POST /leaves`, `PUT /leaves/{id}/review`
- `GET|POST /announcements`, `DELETE /announcements/{id}`
- `GET /notifications`, `PUT /notifications/{id}/read`, `PUT /notifications/read-all`
- `GET|POST /messages`
- `GET /admin/users`, `PUT /admin/users/{id}/approve`, `PUT /admin/users/{id}/status`
- `GET /admin/students`, `GET /admin/faculty`, `GET /admin/audit-logs`, `GET|PUT /admin/settings`
- `GET /reports/academic/pdf` — Download official PDF transcript
- `GET /reports/attendance/excel` — Download attendance `.xlsx` workbook
- `GET /reports/fees/pdf` — Download fee statement PDF
