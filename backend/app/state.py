import json
from pathlib import Path

class StateStore:
    def __init__(self, directory="data/storage"):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.events_file = self.directory / "events.json"
        self.decisions_file = self.directory / "decisions.json"
        self.audit_file = self.directory / "audit.json"

    def load(self):
        def read(path, default):
            if not path.exists(): return default
            return json.loads(path.read_text(encoding="utf-8"))
        return read(self.events_file, []), read(self.decisions_file, []), read(self.audit_file, [])

    def save(self, events, decisions, audits):
        self.events_file.write_text(json.dumps(events, indent=2), encoding="utf-8")
        self.decisions_file.write_text(json.dumps(decisions, indent=2), encoding="utf-8")
        self.audit_file.write_text(json.dumps(audits, indent=2), encoding="utf-8")

    def clear(self):
        for p in (self.events_file, self.decisions_file, self.audit_file):
            if p.exists(): p.unlink()
