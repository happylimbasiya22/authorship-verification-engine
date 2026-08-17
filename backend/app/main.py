from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any
import json, csv, io
from .models import normalize_event, event_dict
from .pipeline import Engine
from .ingest import load_events

app = FastAPI(title="Authorship Verification & Reconciliation Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = Engine()

class EventIn(BaseModel):
    id: str
    source: str
    timestamp: str
    title: str
    abstract: Optional[str] = ""
    authors: Optional[List[str]] = []
    citation_count: Optional[int] = 0

@app.get("/")
def root():
    return {"name": "Authorship Verification Engine", "status": "running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/events")
def ingest_event(payload: EventIn):
    try:
        event = normalize_event(payload.model_dump())
        existing = engine.events + []
        engine.process(existing + [event])
        return {"status": "processed", "event": event_dict(event),
                "decision": engine.decisions[-1], "audit": engine.audits[-1]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/events/batch")
def ingest_batch(payload: List[EventIn]):
    try:
        events = [normalize_event(x.model_dump()) for x in payload]
        decisions, audits = engine.process(events)
        return {"status": "processed", "count": len(events),
                "decisions": decisions, "audit": audits}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    raw = await file.read()
    name = file.filename.lower()
    try:
        if name.endswith(".json"):
            data = json.loads(raw.decode("utf-8"))
            if isinstance(data, dict):
                data = data.get("events", [data])
            events = [normalize_event(x) for x in data]
        elif name.endswith(".csv"):
            rows = csv.DictReader(io.StringIO(raw.decode("utf-8")))
            events = [normalize_event(x) for x in rows]
        else:
            raise ValueError("Upload JSON or CSV.")
        decisions, audits = engine.process(events)
        return {"status": "processed", "count": len(events),
                "decisions": decisions, "audit": audits}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/decisions")
def decisions():
    return engine.decisions

@app.get("/audit")
def audit():
    return engine.audits

@app.get("/events")
def events():
    return [event_dict(e) for e in engine.events]

@app.post("/replay")
def replay(payload: List[EventIn]):
    try:
        events = [normalize_event(x.model_dump()) for x in payload]
        decisions, audits = engine.replay(events)
        return {"status": "replayed", "decisions": decisions, "audit": audits}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/reset")
def reset():
    engine.reset()
    return {"status": "reset"}
