#!/usr/bin/env python3
"""Offline extractive text summarizer by Abdullah Tools.

Summarizes long articles, notes, or reports without any network access,
API key, or third-party dependency. Sentences are scored by word
frequency (a classic TF-style signal) plus a small position bonus, then
the highest-scoring sentences are returned in their original order.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "for",
    "from", "has", "have", "he", "her", "his", "i", "in", "is", "it", "its",
    "of", "on", "or", "she", "so", "that", "the", "their", "them", "then",
    "there", "these", "they", "this", "to", "was", "we", "were", "will",
    "with", "you", "your", "not", "no", "do", "does", "did", "if", "than",
    "too", "very", "can", "just", "also", "into", "over", "after", "before",
}

_WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z'-]*")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")


def split_sentences(text: str) -> list[str]:
    """Split text into sentences, keeping terminal punctuation."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    parts = _SENTENCE_RE.split(cleaned)
    return [p.strip() for p in parts if p.strip()]


def tokenize(text: str) -> list[str]:
    """Lowercase content words, stopwords removed."""
    return [w.lower() for w in _WORD_RE.findall(text)
            if w.lower() not in STOPWORDS and len(w) > 2]


def word_frequencies(text: str) -> Counter:
    return Counter(tokenize(text))


def score_sentences(sentences: list[str], freq: Counter) -> list[float]:
    """Score each sentence: average word frequency + position bonus."""
    if not sentences or not freq:
        return [0.0] * len(sentences)
    max_freq = max(freq.values())
    scores = []
    for i, sentence in enumerate(sentences):
        words = tokenize(sentence)
        if not words:
            scores.append(0.0)
            continue
        base = sum(freq[w] / max_freq for w in words) / math.sqrt(len(words))
        # Lead sentences usually carry the main point; bonus decays fast.
        position_bonus = 0.15 / (1 + i)
        scores.append(base + position_bonus)
    return scores


def summarize(text: str, max_sentences: int = 3) -> str:
    """Return an extractive summary of at most ``max_sentences`` sentences."""
    if max_sentences < 1:
        raise ValueError("max_sentences must be at least 1")
    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    scores = score_sentences(sentences, word_frequencies(text))
    ranked = sorted(range(len(sentences)), key=lambda i: scores[i], reverse=True)
    chosen = sorted(ranked[:max_sentences])
    return " ".join(sentences[i] for i in chosen)


def keywords(text: str, limit: int = 10) -> list[str]:
    """Most frequent content words, most frequent first."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    return [word for word, _ in word_frequencies(text).most_common(limit)]


def reading_time_minutes(text: str, words_per_minute: int = 200) -> float:
    words = len(_WORD_RE.findall(text))
    return round(words / words_per_minute, 2) if words else 0.0


def analyze(text: str, max_sentences: int = 3, keyword_limit: int = 10) -> dict:
    sentences = split_sentences(text)
    return {
        "summary": summarize(text, max_sentences),
        "keywords": keywords(text, keyword_limit),
        "sentence_count": len(sentences),
        "word_count": len(_WORD_RE.findall(text)),
        "reading_time_minutes": reading_time_minutes(text),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="summarizer",
        description="Summarize text offline (Abdullah Tools). No API key needed.",
    )
    parser.add_argument("file", nargs="?", help="Text file to summarize (default: stdin)")
    parser.add_argument("-n", "--sentences", type=int, default=3,
                        help="Maximum sentences in the summary (default: 3)")
    parser.add_argument("-k", "--keywords", type=int, default=10,
                        help="Number of keywords to report (default: 10)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)

    if args.file:
        path = Path(args.file)
        if not path.is_file():
            print(f"error: file not found: {args.file}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        text = sys.stdin.read()

    if not text.strip():
        print("error: no text provided", file=sys.stderr)
        return 2

    result = analyze(text, args.sentences, args.keywords)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(result["summary"])
        print()
        print("Keywords:", ", ".join(result["keywords"]) or "(none)")
        print(f"Words: {result['word_count']} | Sentences: {result['sentence_count']} "
              f"| Reading time: {result['reading_time_minutes']} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
