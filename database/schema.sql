CREATE DATABASE IF NOT EXISTS cognistream;

CREATE TABLE IF NOT EXISTS cognistream.activity_events
(
    event_id String,
    developer_id String,
    developer_name String,
    event_time DateTime,
    source String,
    event_type String,
    duration_minutes UInt16,
    is_coding UInt8,
    is_interruption UInt8,
    repository String,
    ticket_id String
)
ENGINE = MergeTree
ORDER BY (event_time, developer_id);
