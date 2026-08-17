from .conflicts import parse_ts, time_delta_seconds

def resolve(incoming, other, similarity):
    """
    Deterministic rule order:
    1) Exact duplicate content -> existing state.
    2) Same ID / different source -> metadata completeness, then timestamp, then ID.
    3) High similarity -> earliest submission.
    4) If timestamps are within 24h -> completeness.
    5) If still tied -> citation count.
    6) Final deterministic tie -> lexicographic document ID.
    """
    if incoming.event_hash == other.event_hash:
        return _decision(other, 0.99, "duplicate_event", "Exact duplicate event; existing decision retained.")

    close = time_delta_seconds(incoming, other) <= 86400
    high = similarity >= 0.70

    if incoming.id == other.id and incoming.source != other.source:
        if incoming.completeness != other.completeness:
            winner = incoming if incoming.completeness > other.completeness else other
            return _decision(winner, 0.90, "metadata_completeness",
                             "Same document ID across sources; more complete metadata preferred.")
        winner = earliest(incoming, other)
        return _decision(winner, 0.86, "earliest_submission",
                         "Same document ID; timestamps used as deterministic tie-break.")

    if high:
        if not close:
            winner = earliest(incoming, other)
            return _decision(winner, 0.88, "earliest_submission",
                             "High stylistic similarity; earliest submission preferred.")
        if incoming.completeness != other.completeness:
            winner = incoming if incoming.completeness > other.completeness else other
            return _decision(winner, 0.84, "metadata_completeness",
                             "High similarity and close timestamps; more complete metadata preferred.")
        if incoming.citation_count != other.citation_count:
            winner = incoming if incoming.citation_count > other.citation_count else other
            return _decision(winner, 0.80, "citation_count",
                             "High similarity and close timestamps; higher citation count preferred.")
        winner = earliest(incoming, other)
        return _decision(winner, 0.76, "earliest_submission",
                         "High similarity with unresolved tie; earliest timestamp preferred.")

    return _decision(None, 0.35, "conflict_unresolved", "Evidence did not meet the conflict threshold.")

def earliest(a, b):
    ta, tb = parse_ts(a.timestamp), parse_ts(b.timestamp)
    if ta < tb: return a
    if tb < ta: return b
    return a if a.id <= b.id else b

def _decision(winner, confidence, rule, reason):
    return {
        "winner_id": winner.id if winner else None,
        "winner_author": (winner.authors[0] if winner and winner.authors else None),
        "confidence": confidence,
        "rule": rule,
        "reason": reason,
    }
