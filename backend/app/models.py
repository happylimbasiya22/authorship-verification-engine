from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional
import hashlib, json

REQUIRED = ("id", "source", "timestamp", "title")

@dataclass
class Event:
    id: str
    source: str
    timestamp: str
    title: str
    abstract: str = ""
    authors: Optional[List[str]] = None
    citation_count: int = 0
    event_hash: str = ""
    completeness: float = 0.0

    def normalized(self):
        return {
            "id": self.id.strip(),
            "source": self.source.strip(),
            "timestamp": self.timestamp,
            "title": self.title.strip(),
            "abstract": (self.abstract or "").strip(),
            "authors": [str(a).strip() for a in (self.authors or []) if str(a).strip()],
            "citation_count": int(self.citation_count or 0),
        }

def normalize_event(raw: Dict[str, Any]) -> Event:
    missing = [k for k in REQUIRED if raw.get(k) in (None, "")]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
    authors = raw.get("authors", [])
    if isinstance(authors, str):
        authors = [authors]
    try:
        citation_count = int(raw.get("citation_count", 0) or 0)
    except Exception:
        citation_count = 0
    e = Event(
        id=str(raw["id"]),
        source=str(raw["source"]),
        timestamp=str(raw["timestamp"]),
        title=str(raw["title"]),
        abstract=str(raw.get("abstract") or ""),
        authors=authors,
        citation_count=citation_count,
    )
    n = e.normalized()
    payload = json.dumps(n, sort_keys=True, separators=(",", ":"))
    e.event_hash = hashlib.sha256(payload.encode()).hexdigest()
    fields = [bool(n["id"]), bool(n["source"]), bool(n["timestamp"]), bool(n["title"]),
              bool(n["abstract"]), bool(n["authors"]), raw.get("citation_count") is not None]
    e.completeness = round(sum(fields) / len(fields), 3)
    return e

def event_dict(e: Event):
    return asdict(e)
