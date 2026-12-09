import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR.parent / "data"))
RAW_DIR = DATA_DIR / "raw"
EVENTS_FILE = RAW_DIR / "activity_events.csv"
FLOW_GAP_MINUTES = int(os.getenv("FLOW_GAP_MINUTES", "30"))
