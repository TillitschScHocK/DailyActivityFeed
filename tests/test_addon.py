"""Tests for the add-on API.

Run: pip install -r daily_activity_feed/requirements.txt pytest httpx && pytest tests
"""
import importlib.util
import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

APP = Path(__file__).parents[1] / "daily_activity_feed" / "app.py"
EVENT = {"type": "door", "title": "Front door", "text": "Opened"}


def day(offset: int) -> str:
    return (datetime.now() - timedelta(days=offset)).strftime("%Y-%m-%d")


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("MAX_EVENTS", "3")
    monkeypatch.setenv("PORT", "")
    spec = importlib.util.spec_from_file_location("daf_app", APP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def client(app):
    with TestClient(app.app) as test_client:
        yield test_client


def test_priority_and_timestamp_are_stored(client):
    client.post("/api/event", json={**EVENT, "priority": "high", "timestamp": "01:02:03"})
    event = client.get("/api/events/today").json()["events"][0]
    assert (event["priority"], event["timestamp"]) == ("high", "01:02:03")
    assert len(event["id"]) == 32


def test_defaults_and_invalid_priority(client):
    event = client.post("/api/event", json=EVENT).json()["event"]
    assert event["priority"] == "normal" and event["timestamp"]
    assert client.post("/api/event", json={**EVENT, "priority": "x"}).status_code == 422


def test_limit_keeps_newest(client):
    for number in range(5):
        client.post("/api/event", json={**EVENT, "title": str(number)})
    titles = [e["title"] for e in client.get("/api/events/today").json()["events"]]
    assert titles == ["4", "3", "2"]


def test_delete_single_event(client):
    event_id = client.post("/api/event", json=EVENT).json()["event"]["id"]
    assert client.delete(f"/api/event/{event_id}").status_code == 200
    assert client.delete(f"/api/event/{event_id}").status_code == 404
    assert client.get("/api/events/today").json()["count"] == 0


def test_rollover_of_legacy_data(app, client):
    old = [{**EVENT, "title": str(n), "date": day(n)} for n in (1, 2)]
    app.DB_FILE.write_text(json.dumps({"today": old, "yesterday": []}))
    assert client.get("/api/events/today").json()["count"] == 0
    yesterday = client.get("/api/events/yesterday").json()["events"]
    assert [e["title"] for e in yesterday] == ["1"]
    assert "id" in yesterday[0]


def test_clear_after_midnight_keeps_yesterday(app, client):
    app.DB_FILE.write_text(
        json.dumps({"today": [{**EVENT, "date": day(1)}], "yesterday": []})
    )
    assert client.delete("/api/events/today").json()["count"] == 0
    assert client.get("/api/events/yesterday").json()["count"] == 1


@pytest.mark.parametrize(
    "content", [b'{"today": [', b"[]", b'{"today": ["x"]}', b"\xff\xfe\x00"]
)
def test_damaged_file_is_preserved(app, client, content):
    app.DB_FILE.write_bytes(content)
    assert client.get("/api/events/today").json()["count"] == 0
    backups = list(app.DATA_DIR.glob("events.json.corrupt-*"))
    assert [b.read_bytes() for b in backups] == [content]


def test_reading_does_not_rewrite_the_file(app, client):
    client.post("/api/event", json=EVENT)
    before = app.DB_FILE.stat().st_mtime_ns
    client.get("/api/events/today")
    assert app.DB_FILE.stat().st_mtime_ns == before


def test_custom_fields_and_later_video(client):
    stored = client.post(
        "/api/event",
        json={**EVENT, "location": "front", "data": {"n": 1}, "id": "x", "date": "x",
              "video_pending": True},
    ).json()["event"]
    assert (stored["location"], stored["data"]) == ("front", {"n": 1})
    assert stored["id"] != "x" and stored["date"] == day(0)

    url = f"/api/event/{stored['id']}"
    updated = client.patch(url, json={"video": "/a.mp4", "video_pending": False}).json()["event"]
    assert (updated["video"], updated["video_pending"]) == ("/a.mp4", False)
    assert updated["location"] == "front"
    assert client.patch("/api/event/" + "0" * 32, json={}).status_code == 404
