import json
from pathlib import Path
from app.models import normalize_event
from app.pipeline import Engine

FIX = Path(__file__).parents[1] / "data" / "fixtures"

def load(name):
    return [normalize_event(x) for x in json.loads((FIX/name).read_text())]

def test_duplicate_id():
    d, a = Engine().process(load("duplicate_id.json"))
    assert any("duplicate_id_different_source" in x["conflict_type"] for x in d)

def test_stylistic_conflict():
    d, a = Engine().process(load("stylistic_conflict.json"))
    assert any("stylistic_similarity" in x["conflict_type"] for x in d)

def test_late_submission():
    d, a = Engine().process(load("late_submission.json"))
    p202 = next(x for x in d if x["document_id"] == "P202")
    assert p202["resolved_author"] == "John Doe"

def test_missing_author_graceful():
    d, a = Engine().process(load("missing_fields.json"))
    assert d[0]["resolved_author"] is None
    assert d[0]["conflict_type"] == "missing_author"

def test_close_timestamp():
    d, a = Engine().process(load("close_timestamp_conflict.json"))
    p402 = next(x for x in d if x["document_id"] == "P402")
    assert p402["resolved_author"] in ("John Doe", "Jane Smith")

def test_replay_is_deterministic():
    events = load("stylistic_conflict.json")
    e = Engine()
    d1, a1 = e.process(events)
    d2, a2 = e.replay(events)
    assert d1 == d2
    assert [x["events_considered"] for x in a1] == [x["events_considered"] for x in a2]

def test_idempotency():
    events = load("duplicate_id.json")
    e = Engine()
    d1, _ = e.process(events)
    d2, _ = e.process(events + events)
    assert d1 == d2
