from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
import json
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
app = FastAPI()
app.mount("/static",StaticFiles(directory="static"), name = "static")

@app.get("/")
def get_blank():
    return FileResponse("index.html")

@app.get("/api/events")
def get_events():
    with open("data/events.json", "r", encoding="utf-8")as f:
        return json.load(f)

class ExportRequest(BaseModel):
    ids: list[str]


def _escape_ics_text(text: str) -> str:
    return (
        str(text or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def build_ics_from_dicts(events: list[dict]) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Delft Events Aggregator//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    now_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    for ev in events:
        raw_start = ev.get("start_time")
        raw_end = ev.get("end_time")
        if not raw_start:
            continue

        start_dt = datetime.fromisoformat(raw_start)
        end_dt = datetime.fromisoformat(raw_end) if raw_end else start_dt

        desc_parts = [f"Source: {ev.get('source', '')}"]
        if ev.get("info"):
            desc_parts.append(ev["info"])
        if ev.get("url"):
            desc_parts.append(f"Link: {ev['url']}")

        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{ev['id']}@delft-events",
            f"DTSTAMP:{now_stamp}",
            f"DTSTART:{start_dt.strftime('%Y%m%dT%H%M%S')}",
            f"DTEND:{end_dt.strftime('%Y%m%dT%H%M%S')}",
            f"SUMMARY:{_escape_ics_text(ev.get('title', 'Event'))}",
            f"LOCATION:{_escape_ics_text(ev.get('place', ''))}",
            f"DESCRIPTION:{_escape_ics_text(chr(10).join(desc_parts))}",
            f"URL:{ev.get('url', '')}",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


@app.post("/api/export.ics")
def export_ics(payload: ExportRequest):
    if not payload.ids:
        raise HTTPException(status_code=400, detail="No event IDs provided")

    data_path = Path("data/events.json")
    if not data_path.exists():
        raise HTTPException(status_code=404, detail="events.json not found")

    raw_data = json.loads(data_path.read_text(encoding="utf-8"))
    events_list = raw_data if isinstance(raw_data, list) else raw_data.get("events", [])

    selected_ids = set(payload.ids)
    matched = [ev for ev in events_list if ev.get("id") in selected_ids]
    if not matched:
        raise HTTPException(status_code=404, detail="Matching events not found")

    ics_content = build_ics_from_dicts(matched)
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": 'attachment; filename="delft_events.ics"'},
    )