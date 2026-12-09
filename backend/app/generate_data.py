import argparse
import csv
import random
import uuid
from datetime import datetime, timedelta, time
from pathlib import Path
from .config import EVENTS_FILE

NAMES = ["Aarav Sharma", "Diya Mehta", "Kabir Singh", "Ananya Rao",
         "Rohan Verma", "Ishita Kapoor", "Dev Malhotra", "Meera Nair"]
SOURCES = {
    "code": ("vscode", 1, 0), "debug": ("vscode", 1, 0),
    "test": ("vscode", 1, 0), "commit": ("github", 1, 0),
    "pull_request": ("github", 1, 0), "ticket_update": ("jira", 0, 1),
    "slack_message": ("slack", 0, 1), "meeting": ("calendar", 0, 1),
    "code_review": ("github", 0, 1)
}

def generate(days=14, developers=8, output=EVENTS_FILE, seed=42):
    random.seed(seed)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    now = datetime.now().replace(second=0, microsecond=0)
    for dev_idx in range(developers):
        dev_id = f"dev_{dev_idx+1:02d}"
        name = NAMES[dev_idx % len(NAMES)]
        productivity = random.uniform(0.65, 1.35)
        for day_offset in range(days):
            day = (now - timedelta(days=day_offset)).date()
            count = max(8, int(random.randint(12, 22) * productivity))
            current = datetime.combine(day, time(9, random.choice([0, 15, 30, 45])))
            for _ in range(count):
                event_type = random.choices(
                    list(SOURCES.keys()),
                    weights=[35, 9, 10, 8, 7, 7, 12, 5, 7], k=1
                )[0]
                source, coding, interruption = SOURCES[event_type]
                duration = random.randint(5, 45) if coding else random.randint(2, 25)
                current += timedelta(minutes=random.randint(5, 35))
                rows.append({
                    "event_id": str(uuid.uuid4()),
                    "developer_id": dev_id,
                    "developer_name": name,
                    "event_time": current.isoformat(timespec="seconds"),
                    "source": source,
                    "event_type": event_type,
                    "duration_minutes": duration,
                    "is_coding": coding,
                    "is_interruption": interruption,
                    "repository": random.choice(["payments-api", "customer-portal", "data-platform", "mobile-app"]),
                    "ticket_id": f"COG-{random.randint(100, 499)}"
                })
    rows.sort(key=lambda x: x["event_time"])
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} events at {output}")
    return len(rows)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--developers", type=int, default=8)
    parser.add_argument("--output", default=str(EVENTS_FILE))
    args = parser.parse_args()
    generate(args.days, args.developers, args.output)
