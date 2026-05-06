"""
preprocessing.py
----------------
Handles all text cleaning and feature preparation for the ML pipeline.
This module is imported by both train_model.py and app.py.
"""

import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Download required NLTK resources (safe to call multiple times)
nltk.download("stopwords", quiet=True)
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)

# Load English stopwords once at module level (faster)
STOP_WORDS = set(stopwords.words("english"))


def clean_text(text: str) -> str:
    """
    Clean raw email text:
    1. Lowercase everything
    2. Remove URLs
    3. Remove email addresses
    4. Remove special characters and digits
    5. Remove extra whitespace
    6. Tokenize and remove stopwords
    7. Rejoin into a single clean string
    """
    if not isinstance(text, str):
        return ""

    # Lowercase
    text = text.lower()

    # Remove URLs (http/https/www)
    text = re.sub(r"http\S+|www\S+", "", text)

    # Remove email addresses
    text = re.sub(r"\S+@\S+", "", text)

    # Remove special characters, keep only letters and spaces
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Tokenize and remove stopwords
    tokens = word_tokenize(text)
    tokens = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]

    return " ".join(tokens)


def combine_features(subject: str, body: str) -> str:
    """
    Combine subject and body into a single string for vectorization.
    Subject is repeated twice to give it more weight in TF-IDF.
    """
    clean_subject = clean_text(subject)
    clean_body = clean_text(body)
    # Repeat subject so it carries more weight
    return f"{clean_subject} {clean_subject} {clean_body}"


def prepare_text_series(df, subject_col="subject", body_col="body"):
    """
    Apply combine_features row-wise to a pandas DataFrame.
    Returns a Series of cleaned combined text strings.
    """
    return df.apply(
        lambda row: combine_features(row[subject_col], row[body_col]), axis=1
    )
