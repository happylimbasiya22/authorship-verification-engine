import hashlib, json
from datetime import datetime, timezone

def make_audit(document_id, events, comparisons, conflict_types, decision):
    payload = {
        "document_id": document_id,
        "events_considered": [e.id for e in events],
        "comparisons": comparisons,
        "conflict_types": sorted(set(conflict_types)),
        "resolution_rule": decision["rule"],
        "resolution_reason": decision["reason"],
        "resolved_author": decision["winner_author"],
        "confidence_score": decision["confidence"],
    }
    aid = "AUD-" + hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode()
    ).hexdigest()[:10].upper()
    payload["audit_id"] = aid
    payload["created_at"] = datetime.now(timezone.utc).isoformat()
    return payload
