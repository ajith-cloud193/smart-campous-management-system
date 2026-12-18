# Aetheris Smart Campus Management System (3D Next-Gen Edition)

A full-stack, production-oriented **Smart Campus Management Platform** built with **React + TypeScript + Three.js (React Three Fiber)** on the frontend and **Python + Flask + SQLAlchemy + MySQL + Socket.IO** on the backend.

It unifies three role-based portals—**Student Portal**, **Faculty Portal**, and **Administrator Portal**—backed by a single relational database, JWT authentication, RBAC enforcement, real-time notifications, audit trails, and PDF/Excel report generation.

---

## Key Features

### 3D Interactive UI/UX & Accessibility
- **3D Campus Digital Twin** (`frontend/src/three/CampusScene3D.tsx`): Interactive Three.js / React Three Fiber campus scene with clickable academic blocks (`Quantum Block A`, `Aetheris Innovation Dome`, `Photonics Block B`, `Horizon Center C`), rooftop beacons, orbital telemetry rings, OrbitControls, and real-time day/night lighting.
- **3D Animated Auth Screens** (`frontend/src/three/AuthBackground3D.tsx`): Mouse-parallax geometric lattice and particle field.
- **3D Hover Floating Cards** (`frontend/src/components/FloatingCard3D.tsx`): Framer Motion perspective tilt cards with glassmorphism.
- **Performance & Accessibility**: Automatic WebGL capability detection, `Reduced Motion` toggle, and a `2D Mode` graceful fallback.
- **Dark & Light Themes**: Persisted locally and synced to user profiles.

### Security & Authentication
- Student and Faculty registration (Faculty accounts require Administrator approval before sign-in).
- JWT Access & Refresh tokens (`Flask-JWT-Extended`), PBKDF2/Scrypt password hashing (`werkzeug.security`), email verification, forgot/reset password tokens, password change, rate limiting (`Flask-Limiter`), and Marshmallow request validation.
- Strict backend RBAC (`@require_roles(...)`) and immutable security/data `AuditLog` entries.

### Portals
- **Student Portal**: 3D campus overview, KPIs, SGPA/CGPA progression charts, subject-wise & historical attendance, weekly timetable, assignment submission with file uploads, exam schedule, marks & published results, study materials, leave requests, fee payments, direct messages, announcements, and PDF/Excel report downloads.
- **Faculty Portal**: Assigned classes & analytics, batch attendance marking & editing with audit trail, assignment creation & grading, internal/external marks entry & semester result publishing, study material uploads, leave request review, and student messaging.
- **Administrator Portal**: Executive analytics (students, faculty, departments, courses, attendance rate, fee collection stats), user approval & activation/role management, CRUD for departments/courses/subjects/timetables/exams/fees, immutable audit logs, and live system configuration.

---

## Project Architecture

```text
Smart-Campus-Management-System/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy ORM models (25 relational tables)
│   │   ├── routes/          # Flask REST API blueprints & Swagger/OpenAPI
│   │   ├── services/        # GPA engine, PDF/Excel reports, email, notifications, seed
│   │   ├── middleware/      # JWT + RBAC decorators & audit logging
│   │   ├── schemas/         # Marshmallow input validation schemas
│   │   └── utils/           # Response envelopes, pagination, safe file uploads
│   ├── migrations/          # Flask-Migrate / Alembic database migrations
│   ├── tests/               # Pytest auth, RBAC, and E2E workflow tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── wsgi.py
├── frontend/
│   ├── src/
│   │   ├── components/      # DataTable, FloatingCard3D, ProfileSettingsView, Notices/Messages
│   │   ├── context/         # AuthContext (JWT + Socket.IO), ThemeContext (Dark/Light/3D)
│   │   ├── layouts/         # Responsive PortalLayout (sidebar, search, notifications)
│   │   ├── pages/           # Login, Register, ResetPassword, Student/Faculty/Admin Portals
│   │   ├── routes/          # ProtectedRoute RBAC guard
│   │   ├── services/        # Axios client with automatic JWT refresh & file download
│   │   ├── three/           # Three.js / React Three Fiber 3D scenes & error boundary
│   │   └── __tests__/       # Vitest + React Testing Library tests
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── database/
│   └── schema.sql           # MySQL 8.0+ relational schema DDL
├── docs/
│   ├── API.md
│   └── TESTING_REPORT.md
├── compose.yaml             # MySQL + Backend + Frontend Docker Compose stack
└── .env.example
```

---

## Demo Accounts (Seeded Automatically in Development)

| Role | Email | Password | Notes |
| --- | --- | --- | --- |
| **Student** | `student@smartcampus.edu` | `Student@1234` | Enrolled in B.Tech CS Sem 5 |
| **Faculty** | `faculty@smartcampus.edu` | `Faculty@1234` | Assigned CS501 & CS503 |
| **Administrator** | `admin@smartcampus.edu` | `Admin@1234` | Full campus governance |
| **Pending Faculty** | `pending.faculty@smartcampus.edu` | `Faculty@1234` | Demonstrates admin approval flow |

---

## Local Development Setup

### 1. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:FLASK_APP = "wsgi.py"
.\.venv\Scripts\python.exe -m flask db upgrade
.\.venv\Scripts\python.exe -m flask seed
.\.venv\Scripts\python.exe wsgi.py
```
- Backend API runs at `http://localhost:5000/api/v1`
- Interactive Swagger UI runs at `http://localhost:5000/api/v1/docs`

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
- Frontend runs at `http://localhost:5173` (proxying `/api` and `/socket.io` to `http://localhost:5000`).

---

## Docker Compose Production Deployment

1. Copy `.env.example` to `.env` and set strong `SECRET_KEY`, `JWT_SECRET_KEY`, and MySQL credentials.
2. Start the full stack (MySQL 8.4 + Flask Gunicorn Backend + Nginx React Frontend):
```bash
docker compose up --build -d
```
3. Access the platform:
- **Web App**: `http://localhost:3000`
- **Backend API & Swagger Docs**: `http://localhost:5000/api/v1/docs`
- **MySQL**: `localhost:3306` (persisted in the `mysql_data` volume)

---

## Running Automated Tests

### Backend Tests (`pytest`)
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest tests -v
```

### Frontend Tests & Build (`vitest` + `vite build`)
```powershell
cd frontend
npm test
npm run build
```
---

## Project Structure

```text
Smart-Campus-Management-System/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── migrations/
│   ├── tests/
│   └── wsgi.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── routes/
│   │   └── three/
│   └── package.json
├── database/
├── docs/
├── compose.yaml
└── README.md