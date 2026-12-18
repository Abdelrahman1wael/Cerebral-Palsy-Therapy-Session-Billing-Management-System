# Cerebral Palsy Therapy Session Billing & Management System (Django)

A modular, layered Django system for managing Cerebral Palsy patients, therapists, therapy sessions, invoicing, and payments.

## Architecture

- `config/` — Django settings, root URL routing, WSGI/ASGI entrypoints, and shared domain constants (`constants.py`).
- `therapy/models/` — Abstract base (`TimestampedModel`) and domain models (`Patient`, `Therapist`, `TherapySession`, `Invoice`, `Payment`).
- `therapy/middleware/` — `RequestTimingMiddleware` (adds `X-Response-Time-Ms`) and `JsonExceptionMiddleware` (formats domain errors into JSON).
- `therapy/services/` — Pure business logic and validation (`patient_service`, `therapist_service`, `session_service`, `billing_service`, `exceptions`).
- `therapy/controllers/` — Thin HTTP JSON controllers, serializers (`base.py`), and URL routes (`urls.py`).
- `therapy/tests/` — Reusable factories and unit/integration tests across models, middleware, services, and controllers.

## Quick Start

```powershell
.venv\Scripts\python.exe manage.py makemigrations
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py test
.venv\Scripts\python.exe manage.py runserver
```

## API Endpoints

- `GET /api/health/`
- `GET, POST /api/patients/` | `GET, PATCH /api/patients/<id>/`
- `GET, POST /api/therapists/` | `GET, PATCH /api/therapists/<id>/`
- `GET, POST /api/sessions/` | `GET /api/sessions/<id>/`
- `POST /api/sessions/<id>/complete/` | `POST /api/sessions/<id>/cancel/`
- `GET, POST /api/invoices/` | `GET /api/invoices/<id>/`
- `POST /api/invoices/<id>/payments/`
