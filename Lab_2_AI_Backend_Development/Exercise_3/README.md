# Customer Support Ticket System (Flask)

Flask API implementation of the Customer Support Ticket PRD core scope:
- Ticket creation and validation (FR-001, FR-002, FR-004)
- Assignment (manual + auto) and assignment history (FR-005, FR-006, FR-008, FR-010)
- Status management with transition rules and reopen window (FR-011, FR-012, FR-013)
- Comments with public/internal visibility (FR-015, FR-016, FR-019)
- Priority + SLA logic and alerts (FR-020, FR-021)
- RBAC and role restrictions (FR-032, FR-033)
- Email notifications via outbox logging (FR-035)

## Tech Stack
- Flask, SQLAlchemy
- JWT auth (`24h` expiry)
- Bcrypt password hashing (`cost factor 12`)
- Flask-Limiter (`100 requests/minute/user`)
- Bleach input sanitization
- Flasgger Swagger UI
- Pytest

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

API runs at `http://127.0.0.1:5000`.
Swagger UI: `http://127.0.0.1:5000/apidocs`

## Running Tests
```bash
pytest -q
```

## Security Implemented
- JWT auth required by default for `/api/*` except `/api/auth/register` and `/api/auth/login`
- Role-based authorization checks per endpoint
- Password hashing with bcrypt rounds `12`
- Rate limiting `100/min`
- Server-side validation for all core payloads
- XSS protection via HTML sanitization
- File validation: extension + signature + size + max file count
- SQLAlchemy ORM parameterized queries
- HTTPS-only enforcement in production mode

## Notes
- Email sending is implemented as durable outbox records (`email_outbox` table) to keep local/dev deterministic.
- File uploads are saved to `uploads/`.
- DB defaults to SQLite (`support.db`).
