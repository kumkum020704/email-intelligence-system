"""
train_model.py
--------------
Full ML training pipeline for the Email Intelligence System.

What this script does:
1. Loads emails.csv
2. Cleans text using preprocessing.py
3. Trains 4 separate classifiers:
   - Category     (5 classes):  compares LR, NB, RF → saves best by F1
   - Priority     (2 classes):  Logistic Regression  (Urgent / Not Urgent)
   - Sentiment    (3 classes):  Logistic Regression
   - Reply Intent (8 classes):  Logistic Regression
       classes: Apology, Availability Confirmation, Confirmation Required,
                Follow-up, Information Submission, Answer Required,
                Rejection, Thank You
4. Saves all models + vectorizers to models/ folder via joblib
5. Prints classification reports + saves confusion matrix charts

Note: priority_level / urgency / importance are rule-based in app.py — no
separate model is needed for those fields.

Run:
    python train_model.py
"""

import os
import sys
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # non-interactive backend for saving plots
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    accuracy_score,
)

# Add parent dir to path so we can import preprocessing
sys.path.insert(0, os.path.dirname(__file__))
from preprocessing import combine_features

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "emails.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_data():
    """Load and validate the dataset."""
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}\n"
            "Run: python data/generate_dataset.py"
        )
    df = pd.read_csv(DATA_PATH)
    required = {"subject", "body", "category", "priority", "sentiment", "reply_intent"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in dataset: {missing}")
    # Drop rows with missing values in core columns
    df = df.dropna(subset=list(required))
    print(f"[OK] Loaded dataset: {len(df)} rows")
    return df


def build_text_features(df):
    """Combine subject + body into a single cleaned feature string."""
    return df.apply(lambda r: combine_features(r["subject"], r["body"]), axis=1)


def make_pipeline(classifier):
    """Wrap a classifier in a TF-IDF pipeline."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=8000,
            ngram_range=(1, 3),   # unigrams + bigrams + trigrams for phrase matching
            sublinear_tf=True,    # log-scale TF for better performance
        )),
        ("clf", classifier),
    ])


def evaluate_and_save_chart(model_name, y_true, y_pred, labels, save_prefix):
    """Print classification report and save a confusion matrix heatmap."""
    print(f"\n{'='*50}")
    print(f"  Model: {model_name}")
    print(f"{'='*50}")
    print(classification_report(y_true, y_pred, target_names=labels))

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    fig, ax = plt.subplots(figsize=(max(6, len(labels) * 1.5), max(5, len(labels) * 1.2)))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=labels, yticklabels=labels, ax=ax
    )
    ax.set_title(f"Confusion Matrix — {model_name}")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    plt.tight_layout()
    chart_path = os.path.join(MODELS_DIR, f"{save_prefix}_confusion_matrix.png")
    plt.savefig(chart_path, dpi=100)
    plt.close()
    print(f"[Chart] Saved: {chart_path}")


def train_best_category_model(X_train, X_test, y_train, y_test):
    """
    Train and compare Logistic Regression, Naive Bayes, Random Forest.
    Select the model with the highest macro F1 score and save it.
    """
    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=1.0),
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.1),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
    }

    best_name, best_f1, best_pipeline = None, -1, None
    results = {}

    print("\n[Category Classifier] Comparing models...")
    for name, clf in candidates.items():
        pipe = make_pipeline(clf)
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        f1 = f1_score(y_test, y_pred, average="macro")
        acc = accuracy_score(y_test, y_pred)
        results[name] = {"F1 (macro)": round(f1, 4), "Accuracy": round(acc, 4)}
        print(f"  {name:<30} F1={f1:.4f}  Acc={acc:.4f}")
        if f1 > best_f1:
            best_f1, best_name, best_pipeline = f1, name, pipe

    print(f"\n[OK] Best category model: {best_name} (F1={best_f1:.4f})")

    # Save comparison bar chart
    fig, ax = plt.subplots(figsize=(8, 4))
    names = list(results.keys())
    f1s = [results[n]["F1 (macro)"] for n in names]
    bars = ax.barh(names, f1s, color=["#4C72B0", "#DD8452", "#55A868"])
    ax.set_xlabel("Macro F1 Score")
    ax.set_title("Category Classifier — Model Comparison")
    ax.set_xlim(0, 1)
    for bar, val in zip(bars, f1s):
        ax.text(val + 0.01, bar.get_y() + bar.get_height() / 2,
                f"{val:.3f}", va="center")
    plt.tight_layout()
    chart_path = os.path.join(MODELS_DIR, "category_model_comparison.png")
    plt.savefig(chart_path, dpi=100)
    plt.close()
    print(f"[Chart] Saved: {chart_path}")

    # Evaluate best model
    labels = sorted(y_test.unique())
    y_pred_best = best_pipeline.predict(X_test)
    evaluate_and_save_chart("Category — " + best_name, y_test, y_pred_best, labels, "category")

    return best_pipeline


def train_binary_or_multiclass(X_train, X_test, y_train, y_test, task_name, save_prefix):
    """Train a Logistic Regression pipeline for a classification task."""
    pipe = make_pipeline(LogisticRegression(max_iter=1000, C=1.0))
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    labels = sorted(y_test.unique())
    evaluate_and_save_chart(task_name, y_test, y_pred, labels, save_prefix)
    return pipe


# ---------------------------------------------------------------------------
# Main training pipeline
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  Email Intelligence System — Model Training")
    print("=" * 60)

    # 1. Load data
    df = load_data()

    # 2. Build feature column
    print("\n[Step 1] Preprocessing text features...")
    df["features"] = build_text_features(df)

    # 3. Train-test split (80/20 stratified by category for balanced classes)
    X = df["features"]
    X_train, X_test, idx_train, idx_test = train_test_split(
        X, df.index, test_size=0.2, random_state=42, stratify=df["category"]
    )
    print(f"[OK] Train size: {len(X_train)} | Test size: {len(X_test)}")

    # Helper to get labels for a split
    def get_labels(col):
        return df.loc[idx_train, col], df.loc[idx_test, col]

    # -------------------------------------------------
    # 4a. Category classifier (compare 3 models)
    # -------------------------------------------------
    print("\n[Step 2] Training Category Classifier...")
    y_cat_train, y_cat_test = get_labels("category")
    category_model = train_best_category_model(X_train, X_test, y_cat_train, y_cat_test)
    joblib.dump(category_model, os.path.join(MODELS_DIR, "category_model.joblib"))
    print("[Saved] category_model.joblib")

    # -------------------------------------------------
    # 4b. Priority classifier (binary)
    # -------------------------------------------------
    print("\n[Step 3] Training Priority Classifier...")
    y_pri_train, y_pri_test = get_labels("priority")
    priority_model = train_binary_or_multiclass(
        X_train, X_test, y_pri_train, y_pri_test, "Priority", "priority"
    )
    joblib.dump(priority_model, os.path.join(MODELS_DIR, "priority_model.joblib"))
    print("[Saved] priority_model.joblib")

    # -------------------------------------------------
    # 4c. Sentiment classifier (3-class)
    # -------------------------------------------------
    print("\n[Step 4] Training Sentiment Classifier...")
    y_sent_train, y_sent_test = get_labels("sentiment")
    sentiment_model = train_binary_or_multiclass(
        X_train, X_test, y_sent_train, y_sent_test, "Sentiment", "sentiment"
    )
    joblib.dump(sentiment_model, os.path.join(MODELS_DIR, "sentiment_model.joblib"))
    print("[Saved] sentiment_model.joblib")

    # -------------------------------------------------
    # 4d. Reply Intent classifier (6-class)
    # -------------------------------------------------
    print("\n[Step 5] Training Reply Intent Classifier...")
    y_ri_train, y_ri_test = get_labels("reply_intent")
    intent_model = train_binary_or_multiclass(
        X_train, X_test, y_ri_train, y_ri_test, "Reply Intent", "reply_intent"
    )
    joblib.dump(intent_model, os.path.join(MODELS_DIR, "intent_model.joblib"))
    print("[Saved] intent_model.joblib")

    # -------------------------------------------------
    # 5. Save label metadata (useful for the API)
    # -------------------------------------------------
    metadata = {
        "category_labels": sorted(df["category"].unique().tolist()),
        "priority_labels": sorted(df["priority"].unique().tolist()),
        "sentiment_labels": sorted(df["sentiment"].unique().tolist()),
        "intent_labels": sorted(df["reply_intent"].unique().tolist()),
    }
    joblib.dump(metadata, os.path.join(MODELS_DIR, "metadata.joblib"))
    print("[Saved] metadata.joblib")

    print("\n" + "=" * 60)
    print("  Training Complete! All models saved to backend/models/")
    print("=" * 60)
    print("\nNext step: uvicorn app:app --reload")


if __name__ == "__main__":
    main()
