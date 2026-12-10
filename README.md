# Nanu Mobile Repairing (PWA)

*Repair. Manage. Simplify.*

Single-shop internal mobile repair management Progressive Web Application for **Nanu Mobile Repairing** (98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007).

> **No Docker Required:** The backend runs directly with Python, `requirements.txt`, environment variables, Uvicorn, and cloud-hosted Supabase (PostgreSQL, Auth, Storage). `backend/Dockerfile` is kept solely as an optional container deployment option.

## Project Structure

- `backend/`: FastAPI REST API, SQLAlchemy models, Alembic migrations, report generators, encrypted backup tools, and mobile catalogue scripts.
- `supabase/`: Row Level Security (RLS) policies, private storage bucket policies, and initial shop/service seed SQL.
- `.github/workflows/`: Automated CI, daily encrypted database backup, weekly mobile catalogue update, and retention cleanup workflows.
- `render.yaml`: Native Python Render Web Service blueprint (non-Docker).
- `frontend/`: React.js + Vite Progressive Web Application with custom CSS3 design system, owner branding/doodles, and PWA offline shell.

## Running the Frontend Locally

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

* Update `frontend/.env` with `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, and `VITE_SUPABASE_ANON_KEY` (public client key only).
* Run frontend tests: `npm test`
* Build production PWA bundle: `npm run build` (outputs to `frontend/dist`)

### Frontend Deployment (Cloudflare Pages)

- **Root directory:** `frontend`
- **Build command:** `npm ci && npm run build`
- **Build output directory:** `dist`
- **Environment variables:** `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`

## Running the Backend Locally (Without Docker)

### 1. Create a Python Virtual Environment & Install Dependencies

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*(For development and running tests, install `pip install -r requirements-dev.txt` instead.)*

### 2. Configure Environment Variables (Cloud Supabase)

```powershell
copy .env.example .env
```

Update `backend/.env` with your cloud Supabase project settings:
- `DATABASE_URL`: Supabase PostgreSQL connection URI (both `postgresql://...` and `postgresql+psycopg://...` are supported automatically).
- `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWT_SECRET`.
- `BACKUP_ENCRYPTION_KEY`: Strong secret for encrypted cloud backups.

### 3. Run Database Migrations & Seeds

```powershell
cd backend
alembic upgrade head
python scripts/seed_service_categories.py
python scripts/seed_mobile_catalogue.py
```

Then run the SQL scripts in `supabase/policies/` and `supabase/seeds/initial_settings.sql` in the Supabase SQL Editor, and create your staff/owner user in Supabase Auth + `profiles`.

### 4. Start the FastAPI Server with Uvicorn

```powershell
cd backend
uvicorn app.main:app --reload
```

Verify health checks:
- App health: `http://localhost:8000/health`
- Database health: `http://localhost:8000/api/v1/health`

## Deploying Backend Natively on Render (Without Docker)

You can deploy directly via `render.yaml` (Blueprint) or configure a **Web Service** in the Render Dashboard with **Runtime: Python**:

- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Python Version:** Specified in `backend/.python-version` (`3.13.12`)
- **Required Environment Variables:** `APP_ENV=production`, `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWT_SECRET`, `CORS_ORIGINS`, `BACKUP_ENCRYPTION_KEY`, `APP_TIMEZONE=Asia/Kolkata`, `APP_CURRENCY=INR`.

Run `alembic upgrade head` against your Supabase `DATABASE_URL` as a controlled pre-deploy/release step before routing production traffic.

## Running Backend Tests

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v
```
