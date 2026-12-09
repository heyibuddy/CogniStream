"""Mock source adapters: normalize events into the CogniStream event schema."""
from datetime import datetime

def normalize_event(source, developer_id, developer_name, event_type,
                    duration_minutes=10, repository="demo-repo", ticket_id="COG-100"):
    coding_types = {"code", "debug", "test", "commit", "pull_request"}
    interruption_types = {"slack_message", "meeting", "code_review", "ticket_update"}
    return {
        "developer_id": developer_id,
        "developer_name": developer_name,
        "event_time": datetime.now().isoformat(timespec="seconds"),
        "source": source,
        "event_type": event_type,
        "duration_minutes": duration_minutes,
        "is_coding": int(event_type in coding_types),
        "is_interruption": int(event_type in interruption_types),
        "repository": repository,
        "ticket_id": ticket_id
    }
