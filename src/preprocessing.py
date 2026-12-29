"""Text cleaning and normalization utilities for spam detection."""

from __future__ import annotations

import html
import re
from collections.abc import Iterable

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", flags=re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE_RE = re.compile(r"\b(?:\+?\d[\d\s().-]{7,}\d)\b")
_CURRENCY_RE = re.compile(r"[$£€₹]")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")
_WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str | None) -> str:
    """Normalize raw message text for TF-IDF feature extraction.

    Steps:
      - Safely handle None / non-string input.
      - Decode HTML entities and strip HTML tags.
      - Replace URLs, email addresses, phone numbers and currency symbols with
        informative placeholder tokens (their presence is predictive of spam).
      - Lowercase, remove remaining punctuation and collapse whitespace.
    """
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    if not text:
        return ""

    cleaned = html.unescape(text)
    cleaned = _HTML_TAG_RE.sub(" ", cleaned)
    cleaned = _URL_RE.sub(" urltoken ", cleaned)
    cleaned = _EMAIL_RE.sub(" emailtoken ", cleaned)
    cleaned = _PHONE_RE.sub(" phonetoken ", cleaned)
    cleaned = _CURRENCY_RE.sub(" moneytoken ", cleaned)
    cleaned = cleaned.lower()
    cleaned = _NON_ALNUM_RE.sub(" ", cleaned)
    cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def tokenize(text: str | None) -> list[str]:
    """Clean text and split it into whitespace-delimited tokens."""
    cleaned = clean_text(text)
    return cleaned.split() if cleaned else []


def clean_corpus(texts: Iterable[str | None]) -> list[str]:
    """Apply ``clean_text`` to an iterable of messages."""
    return [clean_text(t) for t in texts]
