"""
summarizer.py
-------------
Smart extractive email summarizer — outputs 2-3 concise bullet points.
No LLM used. Pure NLP with NLTK + keyword-guided sentence scoring.

Algorithm:
1. Split body into sentences
2. Score sentences by: keyword relevance (action/time/purpose words) + TF-IDF frequency
3. Pick top 2-3 sentences, deduplicate, trim
4. Format as bullet points (• prefix)
5. Hard-cap at 60 words total
"""

import re
import heapq
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download NLTK resources
nltk.download("punkt",     quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)

STOP_WORDS = set(stopwords.words("english"))

# Keywords that signal important content worth extracting
ACTION_KEYWORDS = {
    "please", "confirm", "reply", "respond", "send", "submit", "provide",
    "complete", "fill", "share", "attach", "schedule", "join", "attend",
    "review", "approve", "verify", "contact", "reach", "update", "inform",
    "required", "needed", "must", "ensure", "request",
}

TIME_KEYWORDS = {
    "today", "tomorrow", "morning", "evening", "tonight", "deadline",
    "by", "before", "until", "within", "asap", "urgently", "immediately",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "am", "pm", "ist", "gmt", "utc", "date", "time", "slot", "week", "month",
}

PURPOSE_KEYWORDS = {
    "interview", "meeting", "appointment", "call", "session", "discussion",
    "payment", "invoice", "bill", "refund", "order", "delivery", "upgrade",
    "issue", "problem", "error", "crash", "bug", "request", "proposal",
    "offer", "opportunity", "position", "job", "role", "joining", "onboarding",
    "report", "review", "feedback", "approval", "budget", "policy",
}

MAX_WORDS = 60
MAX_BULLETS = 3


def _score_sentence(sentence: str, word_freq: dict) -> float:
    """
    Score a sentence using:
    - Normalized word frequency (general importance)
    - Bonus for action / time / purpose keywords (content relevance)
    - Penalty for very long sentences (prefer concise ones)
    """
    words = word_tokenize(sentence.lower())
    if not words:
        return 0.0

    freq_score  = sum(word_freq.get(w, 0) for w in words if w.isalpha())
    action_hits = sum(1 for w in words if w in ACTION_KEYWORDS)
    time_hits   = sum(1 for w in words if w in TIME_KEYWORDS)
    purpose_hits= sum(1 for w in words if w in PURPOSE_KEYWORDS)

    bonus = (action_hits * 2.0) + (time_hits * 1.8) + (purpose_hits * 1.5)

    # Normalize by length to avoid bias toward long sentences
    length_penalty = max(1, len(words))
    return (freq_score + bonus) / length_penalty


def _compute_word_frequencies(text: str) -> dict:
    """Normalized word frequency table (stopwords excluded)."""
    words = word_tokenize(text.lower())
    freq: dict = {}
    for word in words:
        if word.isalpha() and word not in STOP_WORDS:
            freq[word] = freq.get(word, 0) + 1
    if freq:
        max_f = max(freq.values())
        freq = {w: f / max_f for w, f in freq.items()}
    return freq


def _trim_to_word_limit(bullets: list[str], max_words: int) -> list[str]:
    """Trim bullet list so total word count stays within max_words."""
    result, total = [], 0
    for b in bullets:
        wc = len(b.split())
        if total + wc > max_words:
            # Try to truncate this bullet at a sentence boundary
            break
        result.append(b)
        total += wc
    return result or bullets[:1]


def summarize(body: str, num_sentences: int = 2) -> str:
    """
    Generate a concise bullet-point summary of an email body.

    Returns 2-3 bullet points (• ...) capped at 60 words total.
    If the body is very short, returns 1 bullet.
    """
    if not body or not isinstance(body, str):
        return "• No content to summarize."

    body = body.strip()
    sentences = sent_tokenize(body)

    # Strip empty sentences
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return "• No content to summarize."

    # Very short email (1 sentence) → single bullet, possibly truncated
    if len(sentences) == 1:
        bullet = sentences[0]
        words = bullet.split()
        if len(words) > 25:
            bullet = " ".join(words[:25]) + "…"
        return f"• {bullet}"

    # Compute frequency table for scoring
    word_freq = _compute_word_frequencies(body)

    # Score every sentence
    scores = {s: _score_sentence(s, word_freq) for s in sentences}

    # Number of bullets: 2 for short emails, 3 for longer ones
    n_bullets = min(MAX_BULLETS, max(2, len(sentences) // 2))
    n_bullets = min(n_bullets, len(sentences))

    # Pick top sentences by score
    top = heapq.nlargest(n_bullets, scores, key=scores.get)

    # Restore original order
    ordered = [s for s in sentences if s in top]

    # Build bullet strings, each sentence capped at 30 words individually
    bullets = []
    for s in ordered:
        words = s.split()
        if len(words) > 30:
            s = " ".join(words[:30]) + "…"
        bullets.append(s)

    # Enforce global word cap
    bullets = _trim_to_word_limit(bullets, MAX_WORDS)

    return "\n".join(f"• {b}" for b in bullets)
