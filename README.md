# Examination Management Portal (EMP)

A role-based web application for managing examinations (viva, practical, project demo, assessment) in an educational institution. **Admin**, **Examiner** and **Student** users work on one system: the admin sets up courses, exams, rubrics, centers and examiners; examiners create time slots and evaluate students; students register, book slots and view published results.

> **Status:** the REST API, Vue frontend, Redis caching, Celery background jobs and dashboard charts are working. Password hashing and PDF reports are still pending (see [Project status](#project-status)).

## Tech stack

| Layer | Technology |
|---|---|
| API | Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS |
| Database | SQLite (created programmatically, no manual setup) |
| Frontend | Vue 3 (Vite + Vue Router), Axios, Chart.js, plain CSS |
| Cache | Redis with Flask-Caching |
| Background jobs | Celery (worker + Beat) with Redis as broker |
| Mail | SMTP (MailHog for local testing) |

## Project status

| Area | State |
|---|---|
| Database models, seed data, programmatic admin creation | Done |
| REST API: auth, admin, examiner, student (65+ endpoints) | Done and tested |
| Business rules (booking limits, windows, status flow) | Done |
| Vue frontend (admin, examiner and student pages) | Done |
| Exam center management (admin CRUD, examiner picks a center for a slot) | Done |
| Redis caching with expiry | Done |
| Celery jobs: daily reminder, monthly report, student CSV export | Done |
| Admin dashboard charts (Chart.js) | Done |
| JWT secret from environment, token expiry | Done |
| Password hashing | Planned |
| PDF report, PWA | Planned |

## Demo logins (seed data)

| Role | Email | Password |
|---|---|---|
| Admin | admin@example.com | admin123 |
| Examiner | prof_sharma@example.com | exam123 |
| Student | student01@example.com | student123 |

## Getting started

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows   (Linux / WSL: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```

The API runs at `http://127.0.0.1:5000`. On the first start it creates `instance/database.db` and inserts demo data. To reset everything, stop the server, delete `backend/instance/database.db` and start it again.

If Redis is not running when the app starts, caching is switched off and a warning is printed. Start Redis and restart the app to enable it.

### 2. Frontend

Requires Node.js `^22.18.0` or `>=24.12.0`.

```bash
cd frontend
npm install
npm run dev
```

### 3. Redis, Celery and mail (needed for caching and background jobs)

Run each command in its own terminal. Backend commands run inside `backend/` with the virtual environment active.

| What | Command |
|---|---|
| Redis | `redis-server` (Windows: WSL, Docker or Memurai) |
| Mail catcher | `~/MailHog` (SMTP on `localhost:1025`, web inbox at `http://localhost:8025`) |
| API | `python app.py` |
| Celery worker | `celery -A celery_worker.celery_app worker --loglevel=info -P solo` |
| Celery Beat | `celery -A celery_worker.celery_app beat --loglevel=info` |

Notes:
- On Windows the worker needs `-P solo`, and Beat must be started as a separate process (`worker -B` is not supported there).
- MailHog is a standalone program, not a Python package. Download the binary from the MailHog releases page, or run it with Docker: `docker run -d -p 1025:1025 -p 8025:8025 mailhog/mailhog`.
- To test the scheduled jobs quickly, set `TEST_MODE = True` in `celery_worker.py` (jobs run every minute), then set it back to `False`.
- To trigger a job by hand: `python -c "from tasks import send_monthly_report; send_monthly_report.delay(2026, 10)"`.

### Environment variables (all optional for local development)

| Variable | Default | Purpose |
|---|---|---|
| `JWT_SECRET_KEY` | development value | secret used to sign tokens, set your own outside development |
| `CACHE_REDIS_URL` | `redis://localhost:6379/0` | Redis database used for caching |
| `CACHE_TYPE` | `RedisCache` | cache backend |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | Celery broker |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/2` | Celery results |
| `MAIL_HOST`, `MAIL_PORT` | `localhost`, `1025` | SMTP server |
| `MAIL_SENDER` | `exam-portal@example.com` | From address |
| `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_USE_TLS` | empty | only for a real SMTP server (set `MAIL_USE_TLS=1`) |

## Caching

- GET routes for exams, rubrics, slots and courses are cached in Redis with an expiry of 30 to 300 seconds.
- Cache entries are stored per user and role, so one user never sees another user's data.
- Only successful (200) responses are cached.
- Every successful POST, PUT or DELETE clears the cache, so lists never show stale data.
- Cached responses carry a `hit_cache: True` header, which is handy for checking.

## Background jobs (Celery)

| Job | Trigger | What it does |
|---|---|---|
| Daily reminder | Beat, every day at 08:00 | Mails students who have a booked exam slot today or tomorrow |
| Monthly report | Beat, 1st of every month | Mails the admin an HTML activity report for the previous month |
| CSV export | Student clicks **Export History (CSV)**, `POST /student/export` | Builds the student's booking history as CSV and mails it as an attachment |

Marks appear in the CSV only for results the admin has published.

## API notes

Errors always return JSON with a `message` field. Status codes: `400` invalid input, `401` missing or invalid token, `403` wrong role or inactive account, `404` not found, `409` conflict with a business rule, `503` background service unavailable.

## Features by role

**Admin**
- Dashboard counts and charts (bookings by status, bookings per exam, average score per exam, bookings in the last 6 months, students per course)
- Courses: create, edit, deactivate or delete
- Exam centers: create, edit, activate or deactivate, delete (a center used in a slot is only deactivated)
- Exams: create, edit, delete, and move through the status flow
- Rubrics per exam (marks and weightage totals are validated)
- Examiners: create, edit, activate or deactivate, assign to exams
- Students: list, search, view history, activate or deactivate
- View all slots, reschedule a slot, change a slot's examiner
- View all bookings, reschedule a booking
- Publish results

**Examiner**
- Dashboard: assigned exams, slots, booked students, pending evaluations
- Create, edit, delete slots with an exam center (only while the exam is in *Slot Creation*)
- See students booked in each slot
- Evaluate students against the exam rubric, edit an evaluation before publishing
- Mark a slot as completed

**Student**
- Register, log in, edit profile
- Browse exams of their own course, view exam details and rubrics
- Book and cancel slots (one booking per exam)
- Booking history, published results with per-criterion marks and remarks
- Export booking history as CSV by mail

## Exam lifecycle

```
Draft -> Slot Creation -> Booking Open -> Closed -> Completed
```

| Move | Rule enforced |
|---|---|
| Draft to Slot Creation | at least one rubric exists |
| Slot Creation to Booking Open | rubric marks total equals the exam's maximum marks and weightage totals 100 |
| Booking Open to Closed | booking stops, evaluation can start |
| Closed to Completed | no booking is still waiting for evaluation |

Statuses only move one step forward.

## Core business rules (enforced in the API)

- Examiners can create or change slots only when the exam is in *Slot Creation*, and only for exams assigned to them. A slot cannot overlap another slot of the same examiner.
- A slot's maximum students cannot exceed its center's capacity, and a center's capacity cannot be reduced below a seat count an existing slot already uses.
- Students can book only when the exam is *Booking Open*, only for exams of their own course, and only one booking per exam.
- Overbooking is prevented: the seat is checked and reduced in a single database update. A slot becomes *full* at zero seats and *available* again after a cancellation.
- Cancelled bookings are kept (history). Booking again reuses the cancelled record.
- Cancellation is allowed only before the booking deadline.
- Examiners can evaluate only students booked in their own slots, only when the exam is *Closed*, and every rubric criterion needs marks between 0 and its maximum.
- Students see marks only after the admin publishes results (exam must be *Completed*).
- Role is set by the server, never taken from the request.

## Project structure

```
Examination-Management-Portal/
├── backend/
│   ├── app.py              # all API routes, caching setup
│   ├── celery_worker.py    # Celery app, Beat schedule
│   ├── tasks.py            # reminder, monthly report, CSV export, mail sending
│   ├── requirements.txt
│   ├── templates/          # HTML mail templates
│   └── models/
│       ├── model.py        # SQLAlchemy models
│       └── seed.py         # demo data
├── frontend/               # Vue 3 + Vite
│   └── src/
│       ├── views/          # one page per screen
│       ├── components/     # shared UI pieces, ChartCard
│       ├── layouts/        # PortalLayout with sidebar
│       ├── router/
│       └── api.js          # Axios instance
|── README.md
|____openapi.yaml
|_____Report.pdf
```

## Notes