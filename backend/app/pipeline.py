from datetime import datetime
from .similarity import SimilarityEngine
from .conflicts import conflict_type, parse_ts
from .resolver import resolve
from .audit import make_audit
from .models import event_dict

class Engine:
    def __init__(self, threshold=0.70):
        self.similarity = SimilarityEngine(threshold)
        self.events = []
        self.decisions = []
        self.audits = []
        self.seen_hashes = set()

    def reset(self):
        self.events, self.decisions, self.audits = [], [], []
        self.seen_hashes = set()

    def process(self, events):
        self.reset()
        ordered = sorted(events, key=lambda e: (parse_ts(e.timestamp), e.id, e.event_hash))
        for event in ordered:
            self._process_one(event)
        return self.decisions, self.audits

    def _process_one(self, incoming):
        if incoming.event_hash in self.seen_hashes:
            return
        comparisons, all_types = [], []
        winner = None
        relevant = []
        for other in self.events:
            score = self.similarity.compare(incoming, other)
            types = conflict_type(incoming, other, score)
            if types:
                relevant.append(other)
                all_types.extend(types)
                comparisons.append({
                    "against": other.id,
                    "similarity": score,
                    "conflict_types": types
                })
                d = resolve(incoming, other, score)
                if d["winner_id"]:
                    winner = d
        if not relevant:
            author = incoming.authors[0] if incoming.authors else None
            confidence = 0.95 if author else 0.25
            decision = {
                "document_id": incoming.id,
                "resolved_author": author,
                "confidence_score": confidence,
                "conflict_type": "none" if author else "missing_author",
                "resolution_reason": "No conflicting evidence found." if author else "No author claim was supplied.",
                "audit_id": None,
            }
        else:
            decision = {
                "document_id": incoming.id,
                "resolved_author": winner["winner_author"] if winner else (incoming.authors[0] if incoming.authors else None),
                "confidence_score": winner["confidence"] if winner else 0.35,
                "conflict_type": "|".join(sorted(set(all_types))),
                "resolution_reason": winner["reason"] if winner else "Conflict unresolved.",
                "audit_id": None,
            }
        audit = make_audit(incoming.id, relevant + [incoming], comparisons, all_types,
                           {"winner_author": decision["resolved_author"],
                            "confidence": decision["confidence_score"],
                            "rule": "resolved" if relevant else "no_conflict",
                            "reason": decision["resolution_reason"]})
        decision["audit_id"] = audit["audit_id"]
        self.decisions.append(decision)
        self.audits.append(audit)
        self.events.append(incoming)
        self.seen_hashes.add(incoming.event_hash)

    def replay(self, events):
        return self.process(events)
