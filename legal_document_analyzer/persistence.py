"""JSON-file persistence for analysis results (a small document store)."""
import json
import os
import time

from .exceptions import PersistenceError, NotFoundError
from .utils import slugify


class DocumentStore:
    """Stores one JSON file per analysis under a directory."""

    def __init__(self, directory):
        self.directory = str(directory)
        os.makedirs(self.directory, exist_ok=True)

    def _path(self, doc_id):
        safe = slugify(doc_id)
        return os.path.join(self.directory, f"{safe}.json")

    def save(self, result):
        payload = result.to_dict()
        payload["saved_at"] = int(time.time())
        path = self._path(result.document.doc_id)
        tmp = path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2, ensure_ascii=False)
            os.replace(tmp, path)
        except OSError as exc:
            raise PersistenceError(f"could not save analysis: {exc}") from exc
        return path

    def load(self, doc_id):
        path = self._path(doc_id)
        if not os.path.exists(path):
            raise NotFoundError(f"no stored analysis for id '{doc_id}'")
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            raise PersistenceError(f"could not load analysis: {exc}") from exc

    def exists(self, doc_id):
        return os.path.exists(self._path(doc_id))

    def delete(self, doc_id):
        path = self._path(doc_id)
        if not os.path.exists(path):
            raise NotFoundError(f"no stored analysis for id '{doc_id}'")
        os.remove(path)
        return True

    def list_ids(self):
        return sorted(f[:-5] for f in os.listdir(self.directory) if f.endswith(".json"))

    def list_summaries(self):
        summaries = []
        for doc_id in self.list_ids():
            try:
                data = self.load(doc_id)
            except PersistenceError:
                continue
            doc = data.get("document", {})
            summaries.append({
                "doc_id": doc.get("doc_id", doc_id), "title": doc.get("title", ""),
                "risk_score": data.get("risk_score"), "risk_level": data.get("risk_level"),
                "clauses": len(data.get("clauses", [])), "saved_at": data.get("saved_at"),
            })
        return summaries

    def search(self, query):
        """Substring search over stored titles and clause text."""
        q = (query or "").lower()
        if not q:
            return []
        hits = []
        for doc_id in self.list_ids():
            data = self.load(doc_id)
            title = data.get("document", {}).get("title", "")
            clause_hits = sum(1 for c in data.get("clauses", [])
                              if q in (c.get("heading", "") + " " + c.get("text", "")).lower())
            if q in title.lower() or clause_hits:
                hits.append({"doc_id": doc_id, "title": title, "clause_hits": clause_hits})
        return sorted(hits, key=lambda h: -h["clause_hits"])
