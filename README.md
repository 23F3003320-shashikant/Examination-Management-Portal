# Examination Management Portal (EMP)

A role-based web application for managing examinations (viva, practical, project demo, assessment) in an educational institution. **Admin**, **Examiner** and **Student** users work on one system: the admin sets up courses, exams, rubrics and examiners; examiners create time slots and evaluate students; students register, book slots and view published results.

> **Status: work in progress.** The Flask REST API is complete and tested. The Vue frontend, caching and background jobs are still being built (see [Project status](#project-status)).

## Tech stack

| Layer | Technology |
|---|---|
| API | Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS |
| Database | SQLite (created programmatically, no manual setup) |
| Frontend | Vue 3 (Vite + Vue Router), Bootstrap for styling |
| Cache (planned) | Redis |
| Batch jobs (planned) | Celery + Redis |

Only the frameworks listed above are used.

## Project status

| Area | State |
|---|---|
| Database models, seed data, programmatic admin creation | Done |
| REST API: auth, admin, examiner, student (60+ endpoints) | Done and tested |
| Business rules (booking limits, windows, status flow) | Done |
| Vue frontend | Scaffold only, pages in progress |
| Redis caching with expiry | Planned |
| Celery jobs: daily reminder, monthly report, CSV export | Planned |
| Password hashing, JWT secret and token expiry | Planned |
| Charts (Chart.js), PDF/HTML report, responsive/PWA polish | Planned |

## Getting started

### 1. Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirement.txt
python app.py
```

The API runs at `http://127.0.0.1:5000`. On the first start it creates `instance/database.db` and inserts demo data. To reset everything, stop the server, delete `backend/instance/database.db` and start it again.

### 2. Frontend

Requires Node.js `^22.18.0` or `>=24.12.0`.

```bash
cd frontend
npm install
npm run dev
```

## Demo accounts (seed data)

| Role | Email | Password |
|---|---|---|
| Admin | `admin@example.com` | `admin123` |
| Examiner | `prof_sharma@example.com`, `prof_verma@example.com`, `prof_gupta@example.com` | `exam123` |
| Student | `student01@example.com` to `student10@example.com` | `student123` |

Seed data: 3 courses (BCA, BBA, MCA), 3 examiners, 10 students, 3 exams, 4 slots, 10 bookings and 5 evaluations. There is exactly one admin, and there is no admin registration.

## Using the API

Log in, then send the token on every protected request.

```http
POST /login
{ "email_id": "admin@example.com", "password": "admin123" }

GET /admin/dashboard
Authorization: Bearer <token>
```

Errors always return JSON with a `message` field. Status codes: `400` invalid input, `401` missing or invalid token, `403` wrong role or inactive account, `404` not found, `409` conflict with a business rule.

## Features by role

**Admin**
- Dashboard counts and report statistics (stats and chart data)
- Courses: create, edit, deactivate or delete
- Exams: create, edit, delete, and move through the status flow
- Rubrics per exam (marks and weightage totals are validated)
- Examiners: create, edit, activate or deactivate, assign to exams
- Students: list, search, view history, activate or deactivate
- View all slots, reschedule a slot, change a slot's examiner
- View all bookings, reschedule a booking
- Publish results

**Examiner**
- Dashboard: assigned exams, slots, booked students, pending evaluations
- Create, edit, delete slots (only while the exam is in *Slot Creation*)
- See students booked in each slot
- Evaluate students against the exam rubric, edit an evaluation before publishing
- Mark a slot as completed

**Student**
- Register, log in, edit profile
- Browse exams of their own course, view exam details and rubrics
- Book and cancel slots (one booking per exam)
- Booking history, published results with per-criterion marks and remarks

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
│   ├── app.py              # all API routes
│   ├── requirement.txt
│   └── models/
│       ├── model.py        # SQLAlchemy models
│       └── seed.py         # demo data
├── frontend/               # Vue 3 + Vite
│   └── src/
└── README.md
```

## Known limitations (development build)

- Passwords are stored as plain text and the JWT secret is hard-coded; hashing, an environment-based secret and token expiry are planned.
- Redis caching and Celery jobs are not implemented yet.
- Slot and booking windows are controlled by the exam status set by the admin; the date fields are stored and validated but are not yet used to open or close windows automatically.

## Roadmap

1. Vue frontend: login and register, student, examiner and admin screens
2. Redis caching for exams, schedules and rubrics, with expiry
3. Celery jobs: daily exam reminder, monthly report, student CSV export
4. Password hashing, JWT secret and expiry
5. Chart.js analytics, validation polish, responsive UI