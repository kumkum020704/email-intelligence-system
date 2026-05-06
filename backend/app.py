"""
app.py
------
FastAPI backend for the Email Intelligence System.

Endpoints:
  GET  /health              - Server health check
  POST /predict-category    - Predict email category
  POST /predict-priority    - Predict email priority
  POST /predict-sentiment   - Predict email sentiment
  POST /summarize           - Bullet-point summarization of email body
  POST /analyze-email       - Full analysis (all results in one call)

Models are loaded once at startup from backend/models/*.joblib.
Priority level, urgency, and importance are rule-based (no extra model needed).
"""
from __future__ import annotations  # Python 3.8 compatibility

import os
import re
import sys
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Tuple
from pydantic import BaseModel

# Make sure local modules are importable
sys.path.insert(0, os.path.dirname(__file__))
from preprocessing import combine_features
from summarizer import summarize

# ---------------------------------------------------------------------------
# FastAPI app setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Email Intelligence API",
    description="ML-powered email analysis without any LLM API",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Load models at startup
# ---------------------------------------------------------------------------
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

def load_model(filename: str):
    path = os.path.join(MODELS_DIR, filename)
    if not os.path.exists(path):
        return None
    return joblib.load(path)

category_model  = load_model("category_model.joblib")
priority_model  = load_model("priority_model.joblib")
sentiment_model = load_model("sentiment_model.joblib")
intent_model    = load_model("intent_model.joblib")
metadata        = load_model("metadata.joblib")

MODELS_LOADED = all([category_model, priority_model, sentiment_model, intent_model])


# ---------------------------------------------------------------------------
# Rule-based: Reply Intent
# Rules are checked IN ORDER — first match wins.
# ---------------------------------------------------------------------------
INTENT_RULES: list[tuple[str, str]] = [
    # Availability / scheduling (must come BEFORE generic confirmations)
    (
        r"are you available|available for|interview slot|interview on|"
        r"confirm your availability|confirm.*availability|"
        r"meeting slot|schedule.*meeting|schedule.*interview|"
        r"joining.*confirm|please.*join|onboarding.*date|"
        r"can you (make it|attend|join)|"
        r"are you free (for|on)|free.*slot|"
        r"convenient (time|slot|date)|let us know.*availability",
        "Availability Confirmation",
    ),
    # Document / information submission
    (
        r"send.*resume|attach.*resume|submit.*resume|share.*resume|"
        r"send.*cv|attach.*cv|"
        r"send.*document|submit.*document|provide.*document|attach.*document|"
        r"share.*portfolio|send.*portfolio|"
        r"provide.*details|submit.*details|fill.*form|complete.*form|"
        r"upload.*file|send.*certificate|attach.*certificate",
        "Information Submission",
    ),
    # Apology (before rejections to avoid false match on "unfortunately")
    (
        r"\bsorry\b|\bapologi|\bmistake\b|\binconvenience\b|\bregret\b",
        "Apology",
    ),
    # Rejection
    (
        r"\breject\b|\bunable\b|\bcannot\b|\bdecline\b|\bunfortunately\b|"
        r"not possible|won't be able|regret to inform",
        "Rejection",
    ),
    # Answer required (question-style emails)
    (
        r"could you (explain|clarify|tell|let me know|describe)|"
        r"can you (explain|clarify|tell|help|elaborate)|"
        r"what (is|are|does|happened|should)|how (do|does|can|should|to)|"
        r"why (is|are|did|has|have)|please (explain|clarify|elaborate|help me understand)|"
        r"\?\s*$",
        "Answer Required",
    ),
    # Confirmation required (non-availability confirmations)
    (
        r"please confirm|kindly confirm|confirm (receipt|attendance|participation|joining)|"
        r"acknowledge receipt|let us know if you|reply to confirm|"
        r"confirm (your|the) (attendance|participation|receipt|reading)",
        "Confirmation Required",
    ),
    # Follow-up
    (
        r"follow.?up|following up|just checking|checking in|"
        r"remind(er)?|as discussed|as mentioned|per our|"
        r"\bstatus\b|\bprogress\b|\bupdate\b|\bwaiting\b",
        "Follow-up",
    ),
    # Thank-you / appreciation (only if this is the PRIMARY intent)
    (
        r"thank you (for|so much|very much)|thanks (for|so much)|"
        r"\bgrateful\b|\bappreciate\b|great job|well done|"
        r"excellent work|amazing (job|work|help|service)|"
        r"you('ve| have) been (so )?helpful",
        "Thank You",
    ),
]


def rule_based_intent(text: str) -> str:
    """Return the best-matching reply intent using ordered keyword patterns."""
    t = text.lower()
    for pattern, label in INTENT_RULES:
        if re.search(pattern, t):
            return label
    return "Follow-up"  # sensible default


# ---------------------------------------------------------------------------
# Rule-based: Priority (urgency / importance / priority_level)
# ---------------------------------------------------------------------------

# Patterns that → Urgency = Urgent (action + deadline driven)
URGENCY_PATTERNS = [
    # Explicit urgency words
    r"\burgent\b|\basap\b|as soon as possible|immediately|at once|"
    r"\bcritical\b|\bemergency\b|right away",
    # Availability / confirmation requests (inherently time-sensitive)
    r"are you available|please confirm|confirm your availability|"
    r"reply by|respond by|get back by|let me know by|"
    r"interview slot|interview on|meeting slot|"
    r"joining.*confirm|confirm.*joining",
    # Deadline / time-anchored phrases
    r"\btoday\b|\btomorrow\b|\bby morning\b|\bby evening\b|\bby tonight\b|"
    r"by \d{1,2}(:\d{2})?\s*(am|pm)?|"
    r"before \d{1,2}(:\d{2})?\s*(am|pm)|"
    r"\bdeadline\b|\bdue (date|by|today|tomorrow)\b|"
    r"end of (day|week|business|eod)|by (monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
    # Schedule / time-slot confirmation
    r"schedule.*confirm|confirm.*schedule|book.*slot|slot.*confirm|"
    r"please (schedule|reschedule|book)|reschedule.*meeting|"
    r"interview.*\b(9|10|11|12|\d{1,2})(:\d{2})?\s*(am|pm|ist|gmt)",
]

# Patterns that mark the email as Important (but not necessarily Urgent)
IMPORTANCE_PATTERNS = [
    r"\bimportant\b|\bpriority\b|\battention\b|\baction required\b|"
    r"\bplease (review|read|check|complete|fill|respond)\b|"
    r"\bkindly (review|read|check|complete|fill|respond)\b|"
    r"\bfollow.?up\b|\breminder\b|"
    r"\bdeadline\b|\bdue\b|\bpending\b|\boverdue\b|"
    r"\bmeeting\b|\binterview\b|\bappointment\b|\bcall\b|"
    r"\bpayment\b|\binvoice\b|\brefund\b|\border\b|"
    r"\bgrant\b|\bproposal\b|\bapproval\b|\breport\b|\breview\b",
]


def classify_priority_full(text: str) -> dict:
    """
    Returns a dict with:
      urgency       : "Urgent" | "Not Urgent"
      priority_level: "High"   | "Medium" | "Low"
      importance    : "Important" | "Normal"
    """
    t = text.lower()

    is_urgent    = any(re.search(p, t) for p in URGENCY_PATTERNS)
    is_important = any(re.search(p, t) for p in IMPORTANCE_PATTERNS)

    if is_urgent:
        return {"urgency": "Urgent",     "priority_level": "High",   "importance": "Important"}
    elif is_important:
        return {"urgency": "Not Urgent", "priority_level": "Medium", "importance": "Important"}
    else:
        return {"urgency": "Not Urgent", "priority_level": "Low",    "importance": "Normal"}


def predict_priority_full(model, text: str) -> dict:
    """
    Merge rule-based priority classification with the ML model signal.
    Rule-based result takes precedence; ML confidence is kept for display.
    """
    rule_result = classify_priority_full(text)

    # ML model as secondary signal (still shown as 'priority' for backward compat)
    if model is not None:
        proba = model.predict_proba([text])[0]
        idx   = proba.argmax()
        ml_label = model.classes_[idx]
        ml_conf  = round(float(proba[idx]), 4)
    else:
        ml_label = rule_result["urgency"]
        ml_conf  = 1.0

    # Override ml_label with rule-based urgency for the main "priority" field
    rule_result["priority"]            = rule_result["urgency"]   # backward compat
    rule_result["priority_confidence"] = ml_conf
    return rule_result


def predict_intent(text: str) -> Tuple[str, str]:
    """
    Predict reply intent using ML model + rule-based fallback.
    Rule-based wins if:
      - model not loaded, or
      - high-confidence rule matches availability / information patterns (first 2 rules)
    """
    t_lower = text.lower()

    # High-priority overrides: always apply for first two rule groups
    high_priority_patterns = [INTENT_RULES[0][0], INTENT_RULES[1][0]]
    for pattern in high_priority_patterns:
        if re.search(pattern, t_lower):
            label = next(lbl for pat, lbl in INTENT_RULES if pat == pattern)
            return label, "rule-based (high-confidence)"

    if intent_model is None:
        return rule_based_intent(text), "rule-based"

    proba   = intent_model.predict_proba([text])[0]
    max_conf = proba.max()

    if max_conf >= 0.55:
        label = intent_model.classes_[proba.argmax()]
        return label, "model"
    else:
        return rule_based_intent(text), "rule-based (low confidence)"


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------
class EmailInput(BaseModel):
    subject: str = ""
    body: str = ""

class SummarizeInput(BaseModel):
    body: str = ""
    num_sentences: int = 3

class CategoryResponse(BaseModel):
    category: str
    confidence: float

class PriorityResponse(BaseModel):
    priority: str
    confidence: float
    priority_level: str
    urgency: str
    importance: str

class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float

class SummarizeResponse(BaseModel):
    summary: str

class IntentResponse(BaseModel):
    reply_intent: str
    method: str

class FullAnalysisResponse(BaseModel):
    category: str
    category_confidence: float
    priority: str
    priority_confidence: float
    priority_level: str
    urgency: str
    importance: str
    sentiment: str
    sentiment_confidence: float
    summary: str
    reply_intent: str
    intent_method: str


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def check_models_ready():
    if not MODELS_LOADED:
        raise HTTPException(
            status_code=503,
            detail="Models not trained yet. Run: python train_model.py"
        )


def predict_with_confidence(model, text: str) -> Tuple[str, float]:
    proba = model.predict_proba([text])[0]
    idx   = proba.argmax()
    return model.classes_[idx], round(float(proba[idx]), 4)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "models_loaded": MODELS_LOADED,
        "models": {
            "category":  category_model  is not None,
            "priority":  priority_model  is not None,
            "sentiment": sentiment_model is not None,
            "intent":    intent_model    is not None,
        },
    }


@app.post("/predict-category", response_model=CategoryResponse)
def predict_category(req: EmailInput):
    check_models_ready()
    text = combine_features(req.subject, req.body)
    label, conf = predict_with_confidence(category_model, text)
    return CategoryResponse(category=label, confidence=conf)


@app.post("/predict-priority", response_model=PriorityResponse)
def predict_priority_endpoint(req: EmailInput):
    check_models_ready()
    text   = combine_features(req.subject, req.body)
    result = predict_priority_full(priority_model, text)
    return PriorityResponse(
        priority=result["priority"],
        confidence=result["priority_confidence"],
        priority_level=result["priority_level"],
        urgency=result["urgency"],
        importance=result["importance"],
    )


@app.post("/predict-sentiment", response_model=SentimentResponse)
def predict_sentiment(req: EmailInput):
    check_models_ready()
    text = combine_features(req.subject, req.body)
    label, conf = predict_with_confidence(sentiment_model, text)
    return SentimentResponse(sentiment=label, confidence=conf)


@app.post("/summarize", response_model=SummarizeResponse)
def summarize_email(req: SummarizeInput):
    if not req.body.strip():
        raise HTTPException(status_code=400, detail="Email body cannot be empty")
    return SummarizeResponse(summary=summarize(req.body))


@app.post("/analyze-email", response_model=FullAnalysisResponse)
def analyze_email(req: EmailInput):
    """
    Master endpoint — returns all analysis results in a single call.
    Used by the React frontend.
    """
    check_models_ready()

    if not req.subject.strip() and not req.body.strip():
        raise HTTPException(status_code=400, detail="Subject and/or body must not be empty")

    text = combine_features(req.subject, req.body)

    category,  cat_conf  = predict_with_confidence(category_model,  text)
    sentiment, sent_conf = predict_with_confidence(sentiment_model, text)
    pri_result           = predict_priority_full(priority_model, text)
    summary              = summarize(req.body)
    intent, method       = predict_intent(text)

    return FullAnalysisResponse(
        category=category,
        category_confidence=cat_conf,
        priority=pri_result["priority"],
        priority_confidence=pri_result["priority_confidence"],
        priority_level=pri_result["priority_level"],
        urgency=pri_result["urgency"],
        importance=pri_result["importance"],
        sentiment=sentiment,
        sentiment_confidence=sent_conf,
        summary=summary,
        reply_intent=intent,
        intent_method=method,
    )
