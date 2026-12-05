#!/usr/bin/env python3
"""Daily Activity Feed API."""
import json
import logging
import os
import sys
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal, Optional

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict

VERSION = "2.0.0"
SERVICE_NAME = "Daily Activity Feed API"
DAYS = ("today", "yesterday")

logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
logger = logging.getLogger(__name__)
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

# Configuration (empty environment variables fall back to the defaults)
DATA_DIR = Path(os.getenv("DATA_DIR") or "/data")
DB_FILE = DATA_DIR / "events.json"
PORT = int(os.getenv("PORT") or 8099)
MAX_EVENTS = int(os.getenv("MAX_EVENTS") or 100)


def empty_data() -> dict:
    return {day: [] for day in DAYS}


def load_events() -> dict:
    """Load events from the JSON file.

    A damaged file is moved aside instead of being overwritten.
    """
    try:
        raw = DB_FILE.read_bytes()
    except FileNotFoundError:
        return empty_data()

    try:
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("unexpected file structure")
        for day in DAYS:
            events = data.get(day, [])
            if not isinstance(events, list) or not all(
                isinstance(event, dict) for event in events
            ):
                raise ValueError(f"'{day}' is not a list of events")
    except ValueError as err:
        backup = DB_FILE.with_name(
            f"{DB_FILE.name}.corrupt-{datetime.now():%Y%m%d%H%M%S%f}"
        )
        os.replace(DB_FILE, backup)
        logger.error(f"✗ Data file damaged ({err}). Saved a copy as {backup.name}")
        return empty_data()

    return {day: data.get(day, []) for day in DAYS}


def save_events(data: dict) -> None:
    """Write the JSON file atomically, so a crash cannot truncate it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = DB_FILE.with_name(DB_FILE.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.flush()
        os.fsync(file.fileno())
    os.replace(tmp, DB_FILE)


def rollover(data: dict, now: datetime) -> tuple[dict, bool]:
    """Sort all events into today/yesterday by their date and drop older ones."""
    dates = {
        "today": now.strftime("%Y-%m-%d"),
        "yesterday": (now.date() - timedelta(days=1)).strftime("%Y-%m-%d"),
    }
    result = empty_data()
    changed = False

    for source in DAYS:
        for event in data.get(source, []):
            # Events written by older versions may lack a date or an id
            if "date" not in event:
                event["date"] = dates[source]
                changed = True
            if "id" not in event:
                event["id"] = uuid.uuid4().hex
                changed = True

            target = next((d for d in DAYS if dates[d] == event["date"]), None)
            if target != source:
                changed = True
            if target:
                result[target].append(event)

    return result, changed


def current_events() -> dict:
    """Return the stored events after applying the date rollover."""
    data, changed = rollover(load_events(), datetime.now())
    if changed:
        save_events(data)
    return data


class Event(BaseModel):
    # Custom fields are stored on the event as they are
    model_config = ConfigDict(extra="allow")

    type: str
    title: str
    text: str
    image: Optional[str] = None
    priority: Literal["low", "normal", "high"] = "normal"
    timestamp: Optional[str] = None
    video: Optional[str] = None
    video_pending: bool = False


class EventUpdate(BaseModel):
    """Media that may be added after the event was created."""

    image: Optional[str] = None
    video: Optional[str] = None
    video_pending: bool = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    data = current_events()
    logger.info("=========================================")
    logger.info(f"{SERVICE_NAME} {VERSION}")
    logger.info("=========================================")
    logger.info(f"Port: {PORT}")
    logger.info(f"Max events/day: {MAX_EVENTS}")
    logger.info(f"Data: {DB_FILE}")
    logger.info(f"Loaded: {len(data['today'])} today, {len(data['yesterday'])} yesterday")
    logger.info("Ready to accept events")
    logger.info("=========================================")
    yield


app = FastAPI(title=SERVICE_NAME, version=VERSION, lifespan=lifespan)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION, "port": PORT}


@app.post("/api/event")
async def add_event(event: Event):
    """Add a new event to today's feed"""
    try:
        data = current_events()
        now = datetime.now()
        stored = {
            **event.model_dump(),
            "id": uuid.uuid4().hex,
            "timestamp": event.timestamp or now.strftime("%H:%M:%S"),
            "date": now.strftime("%Y-%m-%d"),
        }
        data["today"] = [stored, *data["today"]][:MAX_EVENTS]
        save_events(data)
    except OSError as err:
        logger.error(f"✗ Error saving event: {err}")
        raise HTTPException(status_code=500, detail=str(err)) from err

    logger.info(f"✓ Event: [{event.type}] {event.title}")
    return {"status": "success", "event": stored}


def day_response(day: str) -> dict:
    date = datetime.now().date()
    if day == "yesterday":
        date -= timedelta(days=1)
    events = current_events()[day]
    return {"date": date.strftime("%Y-%m-%d"), "count": len(events), "events": events}


@app.get("/api/events/today")
async def get_today_events():
    """Get all events from today"""
    return day_response("today")


@app.get("/api/events/yesterday")
async def get_yesterday_events():
    """Get all events from yesterday"""
    return day_response("yesterday")


@app.delete("/api/events/{day}")
async def clear_events(day: str):
    """Clear events for a specific day (today or yesterday)"""
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Day must be 'today' or 'yesterday'")

    # Apply the rollover first, otherwise clearing "today" shortly after
    # midnight would delete what is now yesterday
    data = current_events()
    count = len(data[day])
    data[day] = []
    save_events(data)
    logger.info(f"Cleared {count} event(s) for {day}")
    return {"status": "success", "cleared": day, "count": count}


@app.patch("/api/event/{event_id}")
async def update_event(event_id: str, update: EventUpdate):
    """Add media to an existing event"""
    data = current_events()
    for day in DAYS:
        for event in data[day]:
            if event["id"] == event_id:
                event.update(update.model_dump(exclude_unset=True))
                save_events(data)
                return {"status": "success", "event": event}
    raise HTTPException(status_code=404, detail="Event not found")


@app.delete("/api/event/{event_id}")
async def delete_event(event_id: str):
    """Delete a single event"""
    data = current_events()
    for day in DAYS:
        remaining = [e for e in data[day] if e["id"] != event_id]
        if len(remaining) != len(data[day]):
            data[day] = remaining
            save_events(data)
            logger.info(f"Deleted event {event_id}")
            return {"status": "success", "id": event_id}
    raise HTTPException(status_code=404, detail="Event not found")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning", access_log=False)
