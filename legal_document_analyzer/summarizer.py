"""Extractive summarization using term-frequency sentence scoring."""
from .tokenizer import token_frequencies
from .utils import split_sentences, content_words

_BOOST = {"shall", "must", "payment", "terminate", "confidential", "liability",
          "agree", "term", "fee", "notice", "governing"}


def score_sentences(text):
    freq = token_frequencies(text)
    if not freq:
        return []
    max_freq = max(freq.values())
    scored = []
    for i, sentence in enumerate(split_sentences(text)):
        ws = content_words(sentence)
        if len(ws) < 4:
            continue
        score = sum(freq.get(w, 0) / max_freq for w in ws) / len(ws)
        score += 0.15 * sum(1 for w in ws if w in _BOOST)
        if i < 3:
            score += 0.1  # lead bias: opening sentences frame the deal
        scored.append((round(score, 4), i, sentence))
    return scored


def summarize(text, sentences=5):
    scored = score_sentences(text)
    top = sorted(scored, key=lambda x: -x[0])[:max(1, sentences)]
    return [s for _, _, s in sorted(top, key=lambda x: x[1])]


def keyword_summary(text, top_n=10):
    freq = token_frequencies(text)
    return [w for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]]
