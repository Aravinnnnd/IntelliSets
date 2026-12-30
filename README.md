# IntelliSets

AI-driven fitness ecosystem backend built with Python and FastAPI.

## Phase 1: Backend foundation

The initial backend provides application configuration, API routing, PostgreSQL
support, Docker deployment, and a health endpoint.

## Local setup

```bash
python3.15 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
pytest
uvicorn app.main:app --reload
```

API documentation is available at `http://localhost:8000/docs`.

## Live API smoke checks

With the server running, verify the core endpoints:

```bash
curl http://localhost:8000/api/v1/health

curl -H "Content-Type: application/json" \
  -d '{"heart_rate_bpm":120,"resting_heart_rate_bpm":60,"hrv_ms":45,"planned_intensity":"moderate","duration_minutes":45,"fitness_level":"intermediate"}' \
  http://localhost:8000/api/v1/physiology/adapt

curl -H "Content-Type: application/json" \
  -d '{"goal":"strength","fitness_level":"beginner","available_equipment":["dumbbell","bench"],"heart_rate_bpm":120,"planned_intensity":"moderate","duration_minutes":45}' \
  http://localhost:8000/api/v1/coaching/generate
```

Posture and equipment image endpoints are also available under
`/api/v1/posture/analyze` and `/api/v1/equipment/detect`.
