import polars as pl
from .config import EVENTS_FILE, FLOW_GAP_MINUTES

CODING_TYPES = ["code", "debug", "test", "commit", "pull_request"]

def load_events(path=EVENTS_FILE):
    if not path.exists():
        from .generate_data import generate
        generate()
    return pl.read_csv(path, try_parse_dates=True).with_columns(
        pl.col("event_time").cast(pl.Datetime, strict=False)
    ).sort(["developer_id", "event_time"])

def calculate(events=None):
    df = events if events is not None else load_events()
    if df.is_empty():
        return {"summary": {}, "timeseries": [], "developers": [], "events": []}

    # Context switches are transitions between consecutive source applications.
    df = df.with_columns([
        pl.col("source").shift(1).over("developer_id").alias("previous_source"),
        pl.col("event_time").shift(1).over("developer_id").alias("previous_time"),
        pl.col("is_coding").cast(pl.Int64),
        pl.col("is_interruption").cast(pl.Int64)
    ]).with_columns([
        ((pl.col("source") != pl.col("previous_source")) & pl.col("previous_source").is_not_null())
        .cast(pl.Int64).alias("context_switch"),
        pl.col("event_time").dt.date().alias("event_date"),
        pl.when(pl.col("is_coding") == 1).then(pl.col("event_time")).otherwise(None).alias("coding_time")
    ])

    # Build coding blocks per developer. A non-coding event or a gap > threshold ends a block.
    rows = df.select(["developer_id", "event_time", "is_coding", "duration_minutes"]).to_dicts()
    block_focus = {}
    block_ids = {}
    last_by_dev = {}
    active_block = {}
    for row in rows:
        dev = row["developer_id"]
        t = row["event_time"]
        coding = int(row["is_coding"]) == 1
        prev = last_by_dev.get(dev)
        gap = (t - prev).total_seconds() / 60 if prev else 9999
        if coding and (dev not in active_block or gap > FLOW_GAP_MINUTES):
            active_block[dev] = []
        if coding:
            active_block.setdefault(dev, []).append(int(row["duration_minutes"]))
        elif dev in active_block:
            vals = active_block.pop(dev)
            if sum(vals) >= 25:
                block_focus[dev] = block_focus.get(dev, 0) + sum(vals)
        last_by_dev[dev] = t
    for dev, vals in active_block.items():
        if sum(vals) >= 25:
            block_focus[dev] = block_focus.get(dev, 0) + sum(vals)

    summary_row = df.select([
        pl.len().alias("total_events"),
        pl.col("developer_id").n_unique().alias("active_developers"),
        pl.col("duration_minutes").sum().alias("active_minutes"),
        pl.col("is_coding").sum().alias("coding_events"),
        pl.col("is_interruption").sum().alias("interruptions"),
        pl.col("context_switch").sum().alias("context_switches")
    ]).to_dicts()[0]
    focus_total = sum(block_focus.values())
    summary = {
        **summary_row,
        "focus_minutes": focus_total,
        "focus_ratio": round(focus_total / max(1, int(summary_row["active_minutes"])) * 100, 1)
    }

    daily = df.group_by("event_date").agg([
        pl.col("duration_minutes").sum().alias("active_minutes"),
        pl.col("is_coding").sum().alias("coding_events"),
        pl.col("is_interruption").sum().alias("interruptions"),
        pl.col("context_switch").sum().alias("context_switches")
    ]).sort("event_date")
    timeseries = []
    for r in daily.to_dicts():
        timeseries.append({k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in r.items()})

    devs = df.group_by(["developer_id", "developer_name"]).agg([
        pl.len().alias("events"),
        pl.col("duration_minutes").sum().alias("active_minutes"),
        pl.col("is_coding").sum().alias("coding_events"),
        pl.col("is_interruption").sum().alias("interruptions"),
        pl.col("context_switch").sum().alias("context_switches")
    ]).sort("active_minutes", descending=True)
    developers = []
    for r in devs.to_dicts():
        focus = block_focus.get(r["developer_id"], 0)
        r["focus_minutes"] = focus
        r["focus_ratio"] = round(focus / max(1, r["active_minutes"]) * 100, 1)
        developers.append(r)

    event_rows = df.sort("event_time", descending=True).head(100).to_dicts()
    events_out = []
    for r in event_rows:
        events_out.append({k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in r.items()})
    return {"summary": summary, "timeseries": timeseries, "developers": developers, "events": events_out}
