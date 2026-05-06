# Team Task Manager

Team Task Manager is a full-stack task tracking application for small teams. It provides JWT-based authentication, role-based access control, project management, task assignment, dashboard reporting, and a React frontend connected to a Django REST API.

Deployment guide: see `RAILWAY_DEPLOYMENT.md` for the full Railway setup, environment variables, and verification checklist.

## Quick Run

From the project root, use these simple commands:

```bash
./run-backend.sh
./run-frontend.sh
```

If you want both servers in one terminal:

```bash
./run-dev.sh
```

If you prefer not to use `./`, run them through npm from the project root:

```bash
npm run backend
npm run frontend
npm run dev
```

## Tech Stack

- Backend: Django, Django REST Framework, Simple JWT
- Frontend: React with Vite, React Router, Axios
- Database: SQLite for local development, PostgreSQL-ready via `DATABASE_URL`
- Deployment target: Railway-ready backend config included

## Project Structure

- `backend/`: Django API, auth, permissions, seed data, and deployment config
- `frontend/`: React application with login, signup, dashboard, projects, and tasks

## Features

- Custom email-based user model with `ADMIN` and `MEMBER` roles
- JWT auth with signup, login, and protected profile endpoint
- Admin project management with create, edit, delete, and member assignment flows
- Admin-only task creation and assignment
- Member-scoped project/task access
- Member task updates restricted to task status on assigned tasks only
- Dashboard summary with total, completed, and overdue tasks
- Task filtering by status and search by keyword

## Requirement Coverage

- Authentication (Signup/Login): Implemented with REST endpoints and React auth flows.
- Project and team management: Implemented with project create, edit, delete, member assignment, and member-scoped visibility.
- Task creation, assignment, and status tracking: Implemented with admin assignment controls and member status updates.
- Dashboard (tasks, status, overdue): Implemented with total, completed, overdue counts plus recent tasks.
- REST APIs and database: Implemented with Django REST Framework and SQL persistence.
- Proper validations and relationships: Implemented for user roles, project membership, and task assignment integrity.
- Role-based access control: Implemented for Admin and Member behavior across API and UI.

## Submission Checklist

- Live URL: Pending Railway deployment.
- GitHub repo: Pending repository initialization and push.
- README: Included in this workspace.
- 2-5 minute demo video: Pending recording.

## Deployment Status

The codebase includes Railway-ready backend and frontend service configuration, but the live deployment step is still an external action that must be completed from a git-backed repository or an authenticated Railway CLI session.

## Local Setup

### Backend

Use the simple root script when possible:

```bash
./run-backend.sh
```

Manual backend setup:

1. Create or activate the workspace virtual environment.
2. Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

3. Apply migrations:

```bash
export SECRET_KEY='dev-secret-key-that-is-long-enough-for-local'
export DEBUG=True
python manage.py migrate
```

4. Optional: load demo accounts and sample data:

```bash
python manage.py seed_demo_data
```

5. Start the API server:

```bash
python manage.py runserver 127.0.0.1:8000
```

### Frontend

Use the simple root script when possible:

```bash
./run-frontend.sh
```

Manual frontend setup:

1. Install frontend dependencies:

```bash
cd frontend
npm install
```

2. Copy the API env file if needed and adjust the URL:

```bash
cp .env.example .env
```

3. Start the frontend:

```bash
npm run dev -- --host 127.0.0.1
```

## Test Credentials

Available after running `python manage.py seed_demo_data`:

- Admin: `admin@teamtask.local` / `AdminPass123!`
- Member: `member@teamtask.local` / `MemberPass123!`

## API Endpoints

- `POST /api/signup/`
- `POST /api/login/`
- `GET /api/profile/`
- `GET /api/users/`
- `GET, POST /api/projects/`
- `GET, PATCH, DELETE /api/projects/{id}/`
- `GET, POST /api/tasks/`
- `GET, PATCH /api/tasks/{id}/`
- `GET /api/dashboard/`

## Validation and Testing

Backend test suite:

```bash
cd backend
SECRET_KEY='dev-secret-key-that-is-long-enough-for-local' DEBUG=True \
python manage.py test core.tests
```

Frontend production build:

```bash
cd frontend
npm run build
```

## Railway Notes

- Backend `Procfile` is included in `backend/Procfile`.
- Backend config-as-code is included in `backend/railway.json`.
- Frontend config-as-code is included in `frontend/railway.json`.
- The backend uses PostgreSQL via `DATABASE_URL` in production and fails fast if required production env vars are missing.
- Frontend production builds require `VITE_API_BASE_URL` and will not silently fall back to localhost.

## Live URL

Pending Railway deployment.