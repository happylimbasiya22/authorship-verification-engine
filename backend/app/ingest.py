import csv, json
from pathlib import Path
from .models import normalize_event

def load_events(path):
    path = Path(path)
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("events", [data])
        return [normalize_event(x) for x in data]
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as f:
            return [normalize_event(x) for x in csv.DictReader(f)]
    raise ValueError("Only JSON and CSV inputs are supported.")
