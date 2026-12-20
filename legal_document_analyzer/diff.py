"""Clause-level comparison between two document versions."""
from .utils import jaccard, truncate


def compare_clauses(old_clauses, new_clauses, similarity_threshold=0.55):
    """Greedy best-match diff. Returns dict with added/removed/changed/unchanged."""
    unmatched_new = list(range(len(new_clauses)))
    unchanged, changed, removed = [], [], []
    for old in old_clauses:
        best_idx, best_sim = None, 0.0
        for j in unmatched_new:
            sim = jaccard(old.heading + " " + old.text,
                          new_clauses[j].heading + " " + new_clauses[j].text)
            if sim > best_sim:
                best_idx, best_sim = j, sim
        if best_idx is not None and best_sim >= 0.98:
            unmatched_new.remove(best_idx)
            unchanged.append({"heading": old.heading, "similarity": round(best_sim, 3)})
        elif best_idx is not None and best_sim >= similarity_threshold:
            unmatched_new.remove(best_idx)
            changed.append({
                "old_heading": old.heading, "new_heading": new_clauses[best_idx].heading,
                "similarity": round(best_sim, 3),
                "old_excerpt": truncate(old.text, 160),
                "new_excerpt": truncate(new_clauses[best_idx].text, 160),
            })
        else:
            removed.append({"heading": old.heading, "excerpt": truncate(old.text, 160)})
    added = [{"heading": new_clauses[j].heading,
              "excerpt": truncate(new_clauses[j].text, 160)} for j in unmatched_new]
    return {"added": added, "removed": removed, "changed": changed,
            "unchanged": unchanged,
            "summary": {"added": len(added), "removed": len(removed),
                        "changed": len(changed), "unchanged": len(unchanged)}}
