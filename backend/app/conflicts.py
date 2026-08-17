from datetime import datetime, timezone

def parse_ts(value):
    s = value.replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt

def time_delta_seconds(a, b):
    return abs((parse_ts(a.timestamp) - parse_ts(b.timestamp)).total_seconds())

def conflict_type(incoming, other, similarity):
    types = []
    if incoming.id == other.id and incoming.source != other.source:
        types.append("duplicate_id_different_source")
    if incoming.id != other.id and similarity >= 0.70:
        types.append("stylistic_similarity")
    if incoming.authors and other.authors and set(incoming.authors) != set(other.authors) and similarity >= 0.70:
        types.append("author_claim_conflict")
    if similarity >= 0.70 and time_delta_seconds(incoming, other) <= 86400:
        types.append("temporal_overlap")
    return types
