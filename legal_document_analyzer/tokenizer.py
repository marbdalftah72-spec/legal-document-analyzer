"""Tokenizer producing tokens with offsets and kinds."""
import re
from dataclasses import dataclass

_TOKEN_RE = re.compile(
    r"(?P<money>[$€£]\s?\d[\d,]*(?:\.\d+)?)"
    r"|(?P<percent>\d+(?:\.\d+)?\s?%)"
    r"|(?P<email>[\w.+-]+@[\w-]+\.[\w.-]+)"
    r"|(?P<url>https?://[^\s)]+)"
    r"|(?P<number>\d[\d,]*(?:\.\d+)?)"
    r"|(?P<word>[A-Za-z][A-Za-z'\-]*)"
    r"|(?P<punct>[^\sA-Za-z0-9])"
)


@dataclass
class Token:
    text: str
    kind: str
    start: int
    end: int

    @property
    def lower(self):
        return self.text.lower()


def tokenize(text):
    tokens = []
    for m in _TOKEN_RE.finditer(text or ""):
        kind = m.lastgroup or "punct"
        tokens.append(Token(m.group(), kind, m.start(), m.end()))
    return tokens


def token_frequencies(text, content_only=True):
    from .utils import STOPWORDS

    freq = {}
    for tok in tokenize(text):
        if tok.kind != "word":
            continue
        w = tok.lower
        if content_only and (w in STOPWORDS or len(w) <= 2):
            continue
        freq[w] = freq.get(w, 0) + 1
    return freq


def ngrams(text, n=2):
    ws = [t.lower for t in tokenize(text) if t.kind == "word"]
    if n < 1 or len(ws) < n:
        return []
    return [" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)]
