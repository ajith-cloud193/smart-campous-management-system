# Smart Campus Management System
## Local Development Guide

### Overview
This guide explains how to run the frontend and backend simultaneously during local development.

### Backend Setup

1. Open the backend terminal.
2. Navigate to the backend directory.
3. Activate the Python virtual environment.
4. Start the Flask application.

```powershell
python wsgi.py
```

Backend URL:
http://localhost:5000

API Documentation:
http://localhost:5000/api/v1/docs

### Frontend Setup

1. Open a separate terminal.
2. Navigate to the frontend directory.
3. Start the Vite development server.

```powershell
cd frontend
npm run dev
```

Frontend URL:
http://localhost:5173

### Running Both Services

Keep both terminals running simultaneously.

- Frontend: React + TypeScript + Vite
- Backend: Python + Flask
- Database: SQLite (local development)

### Development Verification

- Verify frontend loads in the browser.
- Verify backend server starts successfully.
- Check API connectivity.
- Review browser console for errors.
- Test application navigation and functionality.

### Development Notes

Do not commit environment secrets, database credentials,
or personal information to the repository.