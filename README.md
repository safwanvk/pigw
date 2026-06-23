# Patient Interoperability Gateway (PIGW)

Django micro-service that ingests FHIR R4 Patient resources, encrypts PHI at rest, and exposes sanitized patient data with HIPAA-style access audit logging.

## Requirements

- Python 3.10+
- PostgreSQL 16
- Redis (Celery broker)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

Generate a Fernet encryption key and add it to `.env`:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Required variables in `.env`:

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Django secret |
| `API_INTAKE_KEY` | API key for `POST /api/v1/patient-intake/` |
| `PHI_ENCRYPTION_KEY` | Fernet key for SSN/passport encryption |
| `DB_*` | PostgreSQL connection |
| `REDIS_URL` | Redis for Celery/cache |

## Run the server

### Docker

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

- API: http://localhost:8000
- Health: http://localhost:8000/health/
- Admin: http://localhost:8000/admin/

### Local (without Docker)

```bash
cd backend
export DJANGO_SETTINGS_MODULE=pigw.settings.dev
# Point DB_HOST=localhost in .env if Postgres runs locally
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Run tests

```bash
cd backend
pytest
```

Inside Docker (working directory is already `/app/backend`):

```bash
docker exec pigw_web pytest
```

Tests always use `pigw.settings.test` (SQLite in-memory, `API_INTAKE_KEY=test-intake-key`) even when the container sets `DJANGO_SETTINGS_MODULE=pigw.settings.dev` for the web server.

## API

### 1. Ingest patient (API key)

```bash
curl -X POST http://localhost:8000/api/v1/patient-intake/ \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-intake-key" \
  -d '{
    "resourceType": "Patient",
    "id": "example-123",
    "active": true,
    "name": [{"use": "official", "family": "Chalmers", "given": ["Peter", "James"]}],
    "gender": "male",
    "birthDate": "1980-12-25",
    "identifier": [{"system": "http://hl7.org/fhir/sid/us-ssn", "value": "000-12-3456"}],
    "telecom": [{"system": "phone", "value": "(555) 555-5555", "use": "home"}]
  }'
```

- Returns `201` with `id` (UUID) and `fhir_id`
- Rejects patients under 18 with `400`
- Requires `X-API-Key` header (or `Authorization: Api-Key <key>`)

### 2. Obtain JWT

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "your-password"}'
```

### 3. Retrieve sanitized patient

```bash
curl http://localhost:8000/api/v1/patients/<patient-uuid>/ \
  -H "Authorization: Bearer <access-token>"
```

- SSN masked as `***-**-3456`
- Passport masked if present
- `raw_payload` never returned on GET
- Every access logged to `AccessLog` (timestamp, IP, user)

## PHI encryption design

SSN and passport use **Fernet symmetric encryption** (`cryptography`):

1. `PHI_ENCRYPTION_KEY` loaded from environment (never stored in DB)
2. Custom `EncryptedTextField` encrypts on write, decrypts on ORM read
3. GET endpoint masks values before serialization — full PHI never exposed
4. Full FHIR JSON stored in `raw_payload` for audit (intake only)

## Project structure

```
backend/apps/patient/
  application/   # FHIR parsing, validation, sanitization, intake orchestration
  infra/         # models, encrypted fields, serializers, Celery tasks
  interfaces/    # DRF views, API-key auth, URL routing
```

## Async welcome email

After successful intake, `send_welcome_email` runs via Celery. In dev, output goes to the console email backend.
