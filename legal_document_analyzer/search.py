"""In-memory inverted index over clauses for ranked search."""
import math

from .tokenizer import token_frequencies
from .utils import content_words, truncate


class ClauseIndex:
    def __init__(self):
        self._docs = {}       # key -> (title, clause)
        self._index = {}      # term -> {key: tf}
        self._doc_freq = {}

    def add_document(self, result):
        for clause in result.clauses:
            key = (result.document.doc_id, clause.index)
            self._docs[key] = (result.document.title, clause)
            freq = token_frequencies(clause.heading + " " + clause.text)
            for term, count in freq.items():
                self._index.setdefault(term, {})[key] = count
                self._doc_freq[term] = self._doc_freq.get(term, 0) + 1
        return self

    @property
    def size(self):
        return len(self._docs)

    def search(self, query, limit=10):
        terms = content_words(query or "")
        if not terms or not self._docs:
            return []
        total = len(self._docs)
        scores = {}
        for term in terms:
            postings = self._index.get(term, {})
            idf = math.log(1 + total / (1 + self._doc_freq.get(term, 0)))
            for key, tf in postings.items():
                scores[key] = scores.get(key, 0.0) + (1 + math.log(tf)) * idf
        ranked = sorted(scores.items(), key=lambda kv: -kv[1])[:limit]
        results = []
        for (doc_id, clause_index), score in ranked:
            title, clause = self._docs[(doc_id, clause_index)]
            results.append({
                "doc_id": doc_id, "title": title, "clause_index": clause_index,
                "heading": clause.heading, "clause_type": clause.clause_type,
                "score": round(score, 4), "excerpt": truncate(clause.text, 180),
            })
        return results
