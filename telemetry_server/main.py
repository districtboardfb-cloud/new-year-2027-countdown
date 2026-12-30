
import os
import logging

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="New Year Countdown Telemetry")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("telemetry")

DATABASE_URL = os.getenv("DATABASE_URL")


class LaunchEvent(BaseModel):
    app_version: str = Field(min_length=1, max_length=30)
    timezone: str = Field(min_length=1, max_length=100)
    operating_system: str = Field(min_length=1, max_length=50)


@app.get("/")
def home():
    return {
        "status": "online",
        "service": "New Year Countdown Telemetry"
    }


@app.get("/health")
def health():
    if not DATABASE_URL:
        raise HTTPException(
            status_code=503,
            detail="Database configuration is missing"
        )

    try:
        with psycopg.connect(DATABASE_URL) as connection:
            connection.execute("SELECT 1")

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        logger.exception("Database health check failed")
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.post("/telemetry/launch")
def record_launch(event: LaunchEvent):
    if not DATABASE_URL:
        raise HTTPException(
            status_code=503,
            detail="Database configuration is missing"
        )

    try:
        with psycopg.connect(DATABASE_URL) as connection:
            row = connection.execute(
                """
                INSERT INTO public.launch_events
                    (app_version, timezone, operating_system)
                VALUES
                    (%s, %s, %s)
                RETURNING id, received_at
                """,
                (
                    event.app_version,
                    event.timezone,
                    event.operating_system
                )
            ).fetchone()

        logger.info("Anonymous launch event saved. Event ID: %s", row[0])

        return {
            "success": True,
            "message": "Anonymous launch event saved",
            "event_id": row[0]
        }

    except Exception:
        logger.exception("Failed to save launch event")
        raise HTTPException(
            status_code=503,
            detail="Could not save telemetry event"
        )
