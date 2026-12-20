"""Text utilities shared across subsystems."""
import hashlib
import re
import unicodedata

STOPWORDS = frozenset(
    "the a an and or of to in for on with by as at from is are was were be been "
    "being shall will may must this that these those it its any all each other "
    "such no not if then than so under over between into upon per".split()
)

_WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def normalize_whitespace(text):
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def words(text):
    return _WORD_RE.findall(text or "")


def word_count(text):
    return len(words(text))


def content_words(text):
    return [w.lower() for w in words(text) if w.lower() not in STOPWORDS and len(w) > 2]


def slugify(text, max_length=60):
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (slug[:max_length].strip("-") or "document")


def document_id(text, title=""):
    digest = hashlib.sha256(((title or "") + "\n" + (text or "")).encode("utf-8")).hexdigest()
    return digest[:16]


def split_sentences(text):
    flat = re.sub(r"\s+", " ", text or "").strip()
    if not flat:
        return []
    # Protect common abbreviations from being sentence boundaries.
    protected = re.sub(r"\b(Mr|Mrs|Ms|Dr|Inc|Ltd|Corp|No|Art|Sec)\.", r"\1<dot>", flat)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", protected)
    return [p.replace("<dot>", ".").strip() for p in parts if p.strip()]


def readability(text):
    """Approximate Flesch reading ease (higher = easier)."""
    sents = split_sentences(text)
    ws = words(text)
    if not sents or not ws:
        return 0.0
    syllables = sum(_syllables(w) for w in ws)
    score = 206.835 - 1.015 * (len(ws) / len(sents)) - 84.6 * (syllables / len(ws))
    return round(max(0.0, min(100.0, score)), 2)


def _syllables(word):
    word = word.lower().strip("'")
    if len(word) <= 3:
        return 1
    count = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e"):
        count -= 1
    return max(1, count)


def truncate(text, limit=240):
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def jaccard(a, b):
    sa, sb = set(content_words(a)), set(content_words(b))
    if not sa and not sb:
        return 1.0
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def escape_html(text):
    return (
        (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        .replace('"', "&quot;").replace("'", "&#x27;")
    )
