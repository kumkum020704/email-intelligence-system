"""
summarizer.py
-------------
Extractive email summarizer using word-frequency scoring.
No LLM is used — this is pure NLP with NLTK.

Algorithm:
1. Split body into sentences
2. Clean each sentence and compute word frequencies
3. Score each sentence by summing frequencies of its words
4. Return the top N highest-scoring sentences (in original order)
"""

import re
import heapq
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download NLTK resources
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)

STOP_WORDS = set(stopwords.words("english"))


def _compute_word_frequencies(text: str) -> dict:
    """
    Compute normalized word frequency table from text.
    Words in STOP_WORDS are excluded.
    Frequencies are normalized by dividing by max frequency.
    """
    words = word_tokenize(text.lower())
    freq = {}
    for word in words:
        if word.isalpha() and word not in STOP_WORDS:
            freq[word] = freq.get(word, 0) + 1

    # Normalize so max frequency = 1.0
    if freq:
        max_freq = max(freq.values())
        freq = {w: f / max_freq for w, f in freq.items()}

    return freq


def _score_sentences(sentences: list, word_freq: dict) -> dict:
    """
    Score each sentence by summing the frequencies of its words.
    Longer sentences are penalized slightly to prefer concise sentences.
    """
    scores = {}
    for sentence in sentences:
        words = word_tokenize(sentence.lower())
        word_count = len(words)
        if word_count == 0:
            continue
        raw_score = sum(word_freq.get(w, 0) for w in words if w.isalpha())
        # Normalize by sentence length to avoid bias toward long sentences
        scores[sentence] = raw_score / word_count
    return scores


def summarize(body: str, num_sentences: int = 2) -> str:
    """
    Generate an extractive summary of an email body.

    Args:
        body:          Raw email body text
        num_sentences: Number of sentences to include in summary (default 2)
    """
    if not body or not isinstance(body, str):
        return "No content to summarize."

    # Split into sentences
    sentences = sent_tokenize(body)

    # If email is very short, return it as-is if it's 1 sentence, 
    # but try to summarize if it's longer.
    if len(sentences) <= 1:
        return body.strip()
        
    # Cap num_sentences to avoid returning the whole text for short emails
    actual_num = min(num_sentences, max(1, len(sentences) - 1))


    # Compute word frequencies from the full body
    word_freq = _compute_word_frequencies(body)

    if not word_freq:
        return ". ".join(sentences[:num_sentences])

    # Score each sentence
    sentence_scores = _score_sentences(sentences, word_freq)

    # Pick the top N sentences by score
    top_sentences = heapq.nlargest(
        actual_num, sentence_scores, key=sentence_scores.get
    )


    # Return them in the order they appear in the original text (preserve flow)
    ordered = [s for s in sentences if s in top_sentences]

    return " ".join(ordered)
