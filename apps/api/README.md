# Kinetiq API

FastAPI backend that orchestrates the content compiler pipeline, owns the HTTP surface,
auth, job dispatch (Redis + BullMQ), and platform-connector webhooks.

- Health: `GET /health`
- Interactive docs: `GET /docs`

## Run

```bash
make api          # uvicorn app.main:app --reload --port 8000
```

## Layout

```
app/
  core/config.py   # pydantic-settings (reads .env)
  main.py          # app factory + health
  routers/         # (phase 5+) ideas, scripts, renders, publications
  jobs/            # BullMQ job dispatch
  db/              # SQLAlchemy models + migrations
tests/
```