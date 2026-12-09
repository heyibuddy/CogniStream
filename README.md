# CogniStream — Developer Flow-State & Cognitive Load Analytics

CogniStream is a runnable portfolio project that turns developer activity events into useful focus, interruption, and context-switching analytics. It deliberately avoids claiming to measure a person's true cognitive state: the dashboard uses **observable workflow proxies** such as uninterrupted work blocks, app switches, and interruption events.

## Features
- Synthetic GitHub, Jira, Slack, and VS Code-style activity event generator.
- FastAPI REST API with summary, time-series, developer, and event endpoints.
- Polars-based event processing and flow-block detection.
- Optional ClickHouse persistence (the app remains usable with local generated CSV data).
- React + Vite dashboard with KPI cards, charts, filters, and developer table.
- Apache Airflow DAG example for scheduled generation and processing.
- Docker Compose for the API, UI, and ClickHouse.

## Quick start (recommended: Docker)
Requirements: Docker Desktop.

```bash
docker compose up --build
```

Then open:
- Dashboard: http://localhost:5173
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- ClickHouse HTTP: http://localhost:8123

The API generates demo data on first startup if `data/raw/activity_events.csv` does not exist. To regenerate:
```bash
docker compose exec api python -m app.generate_data --days 14 --developers 8
```

## Run without Docker
Python 3.11+ and Node.js 20+ recommended.

### Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m app.generate_data --days 14 --developers 8
uvicorn app.main:app --reload
```

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
The Vite dev server proxies `/api` requests to `http://localhost:8000`.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health status |
| GET | `/api/summary` | Overall KPI summary |
| GET | `/api/timeseries?days=14` | Daily focus and interruption metrics |
| GET | `/api/developers` | Per-developer metrics |
| GET | `/api/events?limit=100` | Recent activity events |
| POST | `/api/refresh` | Regenerate demo data and refresh analytics |

## Metric definitions
- **Focus minutes:** minutes in detected uninterrupted work blocks (proxy, not a clinical or psychological measurement).
- **Flow block:** a sequence of coding-related events by the same developer with no interruption gap greater than the configured threshold (default 30 minutes).
- **Context switches:** consecutive events by a developer whose source application differs.
- **Interruptions:** Slack messages, meetings, reviews, and other non-coding events that interrupt a coding session.
- **Focus ratio:** focus minutes divided by observed active minutes.

## Project structure
```text
CogniStream/
├── backend/
│   ├── app/                 # FastAPI, generator, analytics, ClickHouse adapter
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                # React + Vite dashboard
├── airflow/dags/            # Example scheduled pipeline DAG
├── database/                # ClickHouse schema
├── data/raw/                # Generated CSV data
├── docs/                    # Architecture and metric notes
├── docker-compose.yml
└── .gitignore
```

## Data and privacy
All included events are synthetic. No real employee monitoring, private messages, or production credentials are collected. If adapting this project for real teams, use transparent consent, data minimization, access controls, and aggregate reporting. Do not use these proxy metrics as a standalone employee performance or mental-health assessment.

## GitHub upload
Create an empty GitHub repository named `CogniStream`, then from this project folder:
```bash
git init
git add .
git commit -m "Initial CogniStream analytics project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/CogniStream.git
git push -u origin main
```
Replace `YOUR_USERNAME` with your GitHub username.
