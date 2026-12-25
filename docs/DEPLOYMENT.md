# Deploying HireMe AI

HireMe AI runs as two services (see `render.yaml`):

| Service | Command | Purpose |
| --- | --- | --- |
| Backend | `uvicorn backend.main:app --host 0.0.0.0 --port $PORT` | FastAPI API |
| Frontend | `streamlit run frontend/app.py` | Streamlit UI |

Live: https://hireme-ai-frontend.onrender.com
(free hosting, so the first load after idle can take a minute)

## Environment variables (backend)

- `SECRET_KEY` — long random string used to sign login tokens. Required in
  production; the code falls back to a development-only value.
- `GROQ_API_KEY` — optional; enables AI resume review, job matching and
  interview questions. Core job features work without it.
- `DATABASE_URL` — optional Postgres URL for a permanent database. Without
  it the app uses local SQLite, which resets when a free instance restarts.
- `ACCESS_TOKEN_EXPIRE_MINUTES` — optional, defaults to 60.

## Environment variables (frontend)

- `API_BASE_URL` — public URL of the backend service. Must match the
  deployed backend exactly, otherwise login and job lists fail silently.

## Notes

- Never commit `.env`; `.env.example` lists the variable names only.
- Explore Jobs / Abroad Companies listings come from public company career
  feeds (`backend/external_jobs.py`) and link out to the company site;
  internal jobs are the ones recruiters post inside the app.
