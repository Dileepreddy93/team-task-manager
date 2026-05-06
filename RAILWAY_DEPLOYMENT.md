# Railway Deployment Guide

This project is prepared for a two-service Railway deployment:

- Backend service rooted at `backend/`
- Frontend service rooted at `frontend/`
- PostgreSQL provisioned through Railway

## Deployment Status

The codebase is deployment-ready, but the live deploy was not executed from this workspace because:

- this workspace is not a git repository yet
- the Railway CLI is not installed and authenticated here

## Files Prepared For Deployment

- `backend/Procfile`
- `backend/requirements.txt`
- `backend/runtime.txt`
- `backend/railway.json`
- `backend/task_manager/settings.py`
- `backend/.env.example`
- `frontend/railway.json`
- `frontend/.env.example`
- `frontend/src/api/client.js`

## Backend Service On Railway

Use `backend/` as the Railway service root directory.

The backend service is configured to:

- install from `requirements.txt`
- run migrations before deploy
- collect static files before deploy
- start with Gunicorn bound to Railway's `$PORT`
- use `/api/health/` as the healthcheck path

### Backend Environment Variables

Set these on the Railway backend service:

```env
SECRET_KEY=<long-random-secret>
DEBUG=False
DATABASE_URL=${{Postgres.DATABASE_URL}}
ALLOWED_HOSTS=<backend-domain-hostname>
BACKEND_PUBLIC_URL=https://<backend-domain>
FRONTEND_URL=https://<frontend-domain>
CORS_ALLOWED_ORIGINS=https://<frontend-domain>
CSRF_TRUSTED_ORIGINS=https://<frontend-domain>,https://<backend-domain>
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
AUTH_REFRESH_COOKIE_NAME=team_task_refresh
AUTH_REFRESH_COOKIE_SECURE=True
AUTH_REFRESH_COOKIE_SAMESITE=None
```

`ALLOWED_HOSTS` must be hostnames only, for example:

```env
ALLOWED_HOSTS=teamtask-api.up.railway.app
```

## Frontend Service On Railway

Use `frontend/` as the Railway service root directory.

The frontend service is configured to:

- build with `npm run build`
- start with `npm run start`
- serve the built app on Railway's `$PORT`
- use `/` as the healthcheck path

### Frontend Environment Variables

Set this on the Railway frontend service before deploy:

```env
VITE_API_BASE_URL=https://<backend-domain>/api
```

This value is required for production builds. The frontend no longer falls back to localhost in production.

## Railway GitHub Deployment Steps

### Backend

1. Push this project to GitHub.
2. Create a new Railway project.
3. Add a PostgreSQL service.
4. Add a new service from GitHub and point it to this repository.
5. Set the backend service root directory to `backend`.
6. Generate a Railway public domain for the backend service.
7. Add all backend environment variables.
8. Set `DATABASE_URL` to the PostgreSQL service's `DATABASE_URL` reference.
9. Deploy the backend service.
10. Verify `/api/health/` returns `200`.

### Frontend

1. Add another service from the same GitHub repository.
2. Set the frontend service root directory to `frontend`.
3. Generate a Railway public domain for the frontend service.
4. Set `VITE_API_BASE_URL=https://<backend-domain>/api`.
5. Deploy the frontend service.
6. Verify the app loads and can reach the backend.

### Final Cross-Service Variable Update

After both domains are generated:

1. Update backend `FRONTEND_URL`.
2. Update backend `CORS_ALLOWED_ORIGINS`.
3. Update backend `CSRF_TRUSTED_ORIGINS`.
4. Update backend `BACKEND_PUBLIC_URL` if necessary.
5. Redeploy the backend service.

## Railway CLI Deployment Steps

### Backend

```bash
cd backend
railway login
railway init
railway add
railway up
```

Then:

1. add PostgreSQL in the Railway project
2. set backend variables in the Railway dashboard
3. redeploy the backend service
4. generate a public domain

### Frontend

```bash
cd frontend
railway init
railway up
```

Then:

1. set `VITE_API_BASE_URL`
2. redeploy the frontend service
3. generate a public domain

## Local Production-Style Validation Commands

### Backend deploy check

```bash
cd backend
SECRET_KEY='prod-secret-key-for-validation-only-1234567890-abcdef' \
DEBUG=False \
DATABASE_URL='postgresql://railway:railway@127.0.0.1:5432/teamtask' \
ALLOWED_HOSTS='teamtask-api.up.railway.app' \
BACKEND_PUBLIC_URL='https://teamtask-api.up.railway.app' \
FRONTEND_URL='https://teamtask-app.up.railway.app' \
CORS_ALLOWED_ORIGINS='https://teamtask-app.up.railway.app' \
CSRF_TRUSTED_ORIGINS='https://teamtask-app.up.railway.app,https://teamtask-api.up.railway.app' \
"../.venv/bin/python" manage.py check --deploy
```

### Backend static collection

```bash
cd backend
SECRET_KEY='prod-secret-key-for-validation-only-1234567890-abcdef' \
DEBUG=False \
DATABASE_URL='postgresql://railway:railway@127.0.0.1:5432/teamtask' \
ALLOWED_HOSTS='teamtask-api.up.railway.app' \
BACKEND_PUBLIC_URL='https://teamtask-api.up.railway.app' \
FRONTEND_URL='https://teamtask-app.up.railway.app' \
CORS_ALLOWED_ORIGINS='https://teamtask-app.up.railway.app' \
CSRF_TRUSTED_ORIGINS='https://teamtask-app.up.railway.app,https://teamtask-api.up.railway.app' \
"../.venv/bin/python" manage.py collectstatic --noinput
```

### Frontend production build

```bash
cd frontend
VITE_API_BASE_URL='https://teamtask-api.up.railway.app/api' npm run build
```

## Post-Deployment Verification Checklist

Run these checks after both Railway services are live:

1. Open the frontend domain and confirm the app shell loads.
2. Open `https://<backend-domain>/api/health/` and confirm `{"status":"ok"}`.
3. Sign up a new member account.
4. Log in with an existing admin account.
5. Confirm the frontend sends requests to the Railway backend, not localhost.
6. Confirm login stores access state and protected routes load.
7. Confirm logout clears the session and redirects to login.
8. Confirm admin users can create, edit, and delete projects.
9. Confirm admin users can create and assign tasks.
10. Confirm member users can only see their assigned tasks.
11. Confirm member users can update only task status.
12. Confirm dashboard counts load correctly.
13. Confirm browser devtools show no CORS errors.
14. Confirm browser console shows no runtime errors.

## Recommended Submission Outputs

- Live URL: frontend Railway domain
- GitHub repo: repository URL after push
- README: `README.md`
- Demo video: short walkthrough of login, project creation, task assignment, member flow, and dashboard