from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from .analytics import calculate, load_events
from .generate_data import generate

app = FastAPI(title="CogniStream API", version="1.0.0",
              description="Developer workflow analytics using synthetic activity data.")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"]
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "cognistream-api"}

@app.get("/api/summary")
def summary():
    return calculate()["summary"]

@app.get("/api/timeseries")
def timeseries(days: int = Query(default=14, ge=1, le=90)):
    data = calculate()["timeseries"]
    return data[-days:]

@app.get("/api/developers")
def developers():
    return calculate()["developers"]

@app.get("/api/events")
def events(limit: int = Query(default=50, ge=1, le=500)):
    return calculate()["events"][:limit]

@app.post("/api/refresh")
def refresh(days: int = Query(default=14, ge=1, le=90),
            developers: int = Query(default=8, ge=1, le=50)):
    count = generate(days=days, developers=developers)
    return {"status": "refreshed", "events_generated": count}
