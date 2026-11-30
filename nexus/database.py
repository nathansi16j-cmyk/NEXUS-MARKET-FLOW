
import os
import json
from datetime import datetime, timezone

DATABASE_URL = os.getenv("DATABASE_URL", "")

def connect():
    if not DATABASE_URL:
        return None

    import psycopg
    return psycopg.connect(DATABASE_URL)

def initialize():
    conn = connect()
    if conn is None:
        return

    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS odds_history (
                    id BIGSERIAL PRIMARY KEY,
                    event_id TEXT NOT NULL,
                    bookmaker TEXT NOT NULL,
                    market TEXT NOT NULL,
                    selection TEXT NOT NULL,
                    line TEXT NOT NULL DEFAULT '',
                    odds DOUBLE PRECISION NOT NULL,
                    captured_at TIMESTAMPTZ NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id BIGSERIAL PRIMARY KEY,
                    event_id TEXT NOT NULL,
                    alert_type TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    payload JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_odds_event
                ON odds_history(event_id, captured_at)
            """)

def save_odds(rows):
    conn = connect()
    if conn is None:
        return

    now = datetime.now(timezone.utc)

    with conn:
        with conn.cursor() as cur:
            for row in rows:
                cur.execute("""
                    INSERT INTO odds_history
                    (event_id, bookmaker, market, selection, line, odds, captured_at)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)
                """, (
                    str(row["event_id"]),
                    row["bookmaker"],
                    row["market"],
                    row["selection"],
                    str(row.get("line", "")),
                    float(row["odds"]),
                    now
                ))

def save_alert(event_id, alert_type, score, payload):
    conn = connect()
    if conn is None:
        return

    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO alerts
                (event_id, alert_type, score, payload, created_at)
                VALUES (%s,%s,%s,%s,%s)
            """, (
                str(event_id),
                alert_type,
                score,
                json.dumps(payload),
                datetime.now(timezone.utc)
            ))
