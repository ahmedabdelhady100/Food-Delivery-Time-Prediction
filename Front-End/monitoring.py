import json
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = LOG_DIR / "monitoring.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("delivery-monitoring")

LATENCY_THRESHOLD_MS = 500.0


def init_db() -> None:
    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                model_version TEXT NOT NULL,
                preparation_time_min REAL,
                road_distance_km REAL,
                traffic_level TEXT,
                vehicle_type TEXT,
                pickup_zone TEXT,
                prediction_min REAL NOT NULL,
                latency_ms REAL NOT NULL,
                high_latency_alert INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS validation_errors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                raw_input TEXT NOT NULL,
                errors TEXT NOT NULL
            )
        """)
        conn.commit()


init_db()


def log_prediction(
    input_data: dict,
    prediction: float,
    latency_ms: float,
    model_version: str = "v1",
) -> dict:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    is_alert = int(latency_ms > LATENCY_THRESHOLD_MS)

    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        conn.execute(
            """
            INSERT INTO predictions (
                timestamp, model_version, preparation_time_min, road_distance_km,
                traffic_level, vehicle_type, pickup_zone, prediction_min,
                latency_ms, high_latency_alert
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ts,
                model_version,
                input_data["Preparation_Time_Min"],
                input_data["Road_Distance_km"],
                input_data["Traffic_Level"],
                input_data["Vehicle_Type"],
                input_data["Pickup_Zone"],
                round(float(prediction), 2),
                round(float(latency_ms), 2),
                is_alert,
            ),
        )
        conn.commit()

    event = {
        "timestamp": ts,
        "event": "prediction",
        "model_version": model_version,
        "input": input_data,
        "prediction_min": round(float(prediction), 2),
        "latency_ms": round(float(latency_ms), 2),
        "high_latency_alert": bool(is_alert),
    }

    if is_alert:
        logger.warning(json.dumps(event))
    else:
        logger.info(json.dumps(event))

    return event


def log_validation_error(raw_input: dict, errors: list) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        conn.execute(
            "INSERT INTO validation_errors (timestamp, raw_input, errors) VALUES (?, ?, ?)",
            (ts, json.dumps(raw_input), json.dumps(errors)),
        )
        conn.commit()

    logger.warning(json.dumps({
        "timestamp": ts,
        "event": "validation_error",
        "raw_input": raw_input,
        "errors": errors,
    }))


def get_monitoring_stats() -> dict:
    with sqlite3.connect(DB_PATH, timeout=10) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(AVG(prediction_min), 0),
                COALESCE(AVG(latency_ms), 0),
                COALESCE(MAX(latency_ms), 0),
                COALESCE(SUM(high_latency_alert), 0)
            FROM predictions
        """).fetchone()

    return {
        "total_predictions": row[0],
        "avg_prediction_min": round(row[1], 2),
        "avg_latency_ms": round(row[2], 2),
        "max_latency_ms": round(row[3], 2),
        "high_latency_count": int(row[4]),
    }
