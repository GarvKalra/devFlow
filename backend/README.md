# ServicePulse — Backend

Run locally (sqlite default):

1. Create and activate a virtualenv

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Start the app

```bash
UVICORN_WORKERS=1 DATABASE_URL=sqlite:///./dev.db uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

3. API docs: http://localhost:8000/docs

Notes:
- Set `DATABASE_URL` to a Postgres URL to use PostgreSQL.
- The background scheduler polls registered services' `healthUrl` and updates their status.