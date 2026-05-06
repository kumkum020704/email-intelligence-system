"""
app.py
------
FastAPI backend for the Email Intelligence System.

Endpoints:
  GET  /health              - Server health check
  POST /predict-category    - Predict email category
  POST /predict-priority    - Predict email priority (Urgent / Not Urgent)
  POST /predict-sentiment   - Predict email sentiment
  POST /summarize           - Extractive summarization of email body
  POST /analyze-email       - Full analysis (all 5 results in one call)

Models are loaded once at startup from backend/models/*.joblib.
"""
from __future__ import annotations  # Python 3.8 compatibility

import os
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
    version="1.0.0",
)

# Allow React dev server (localhost:5173) and production origins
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
    """Load a joblib file; return None if not found (graceful degradation)."""
    path = os.path.join(MODELS_DIR, filename)
    if not os.path.exists(path):
        return None
    return joblib.load(path)


# Models are loaded once — reused across requests (fast)
category_model  = load_model("category_model.joblib")
priority_model  = load_model("priority_model.joblib")
sentiment_model = load_model("sentiment_model.joblib")
intent_model    = load_model("intent_model.joblib")
metadata        = load_model("metadata.joblib")

MODELS_LOADED = all([category_model, priority_model, sentiment_model, intent_model])


# ---------------------------------------------------------------------------
# Rule-based fallback for Reply Intent
# (used when model confidence is low or model not available)
# ---------------------------------------------------------------------------
INTENT_RULES = {
    "sorry|apolog|mistake|error|inconvenience|regret": "Apology",
    "follow.?up|remind|update|status|progress|waiting": "Follow-up",
    "confirm|received|noted|understood|acknowledged|agree|available|yes|sure": "Confirmation",
    "reject|unable|cannot|decline|unfortunately|not possible|no": "Rejection",
    "more detail|clarif|explain|elaborate|information|could you|available.?|can we|meeting|schedule|call": "Request for more details",
    "thank|grateful|appreciate|great job|well done|excellent|thanks": "Thank you response",
}

# New Rule-based fallback for Priority
PRIORITY_RULES = {
    "urgent|asap|immediately|at once|critical|emergency|deadline|soon as possible|fast": "Urgent",
    "important|priority|attention": "Urgent",
}


import re

def rule_based_intent(text: str) -> str:
    """Predict reply intent using keyword patterns as a fallback."""
    text_lower = text.lower()
    for pattern, intent in INTENT_RULES.items():
        if re.search(pattern, text_lower):
            return intent
    return "Follow-up"  # sensible default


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

class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float

class SummarizeResponse(BaseModel):
    summary: str

class IntentResponse(BaseModel):
    reply_intent: str
    method: str  # "model" or "rule-based"

class FullAnalysisResponse(BaseModel):
    category: str
    category_confidence: float
    priority: str
    priority_confidence: float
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
    """Get prediction and confidence (max probability) from a pipeline."""
    proba = model.predict_proba([text])[0]
    idx = proba.argmax()
    label = model.classes_[idx]
    confidence = round(float(proba[idx]), 4)
    return label, confidence


def predict_priority(model, text: str) -> Tuple[str, float, str]:
    """Predict priority with rule-based fallback for strong keywords."""
    text_lower = text.lower()
    
    # Force 'Urgent' if specific strong keywords are present
    for pattern in PRIORITY_RULES.keys():
        if re.search(pattern, text_lower):
            return "Urgent", 1.0, "rule-based (keyword match)"
            
    if model is None:
        return "Not Urgent", 0.5, "default"
        
    label, conf = predict_with_confidence(model, text)
    return label, conf, "model"

def predict_intent(text: str) -> Tuple[str, str]:
    """Predict intent, falling back to rule-based if confidence is low."""
    text_lower = text.lower()
    
    # Priority keyword check for intent (if asking for availability)
    if re.search(r"available|schedule|meeting|call|can we", text_lower):
        return "Request for more details", "rule-based (availability check)"

    if intent_model is None:
        return rule_based_intent(text), "rule-based"

    proba = intent_model.predict_proba([text])[0]
    max_conf = proba.max()

    if max_conf >= 0.50:  # Increased threshold for higher precision
        label = intent_model.classes_[proba.argmax()]
        return label, "model"
    else:
        return rule_based_intent(text), "rule-based (low confidence)"



# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "models_loaded": MODELS_LOADED,
        "models": {
            "category":  category_model is not None,
            "priority":  priority_model is not None,
            "sentiment": sentiment_model is not None,
            "intent":    intent_model is not None,
        }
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
    text = combine_features(req.subject, req.body)
    label, conf, method = predict_priority(priority_model, text)
    return PriorityResponse(priority=label, confidence=conf)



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
    summary = summarize(req.body, num_sentences=req.num_sentences)
    return SummarizeResponse(summary=summary)


@app.post("/analyze-email", response_model=FullAnalysisResponse)
def analyze_email(req: EmailInput):
    """
    Master endpoint — returns all 5 analysis results in a single call.
    This is what the React frontend uses.
    """
    check_models_ready()

    if not req.subject.strip() and not req.body.strip():
        raise HTTPException(status_code=400, detail="Subject and/or body must not be empty")

    text = combine_features(req.subject, req.body)

    category,  cat_conf  = predict_with_confidence(category_model,  text)
    priority,  pri_conf, pri_method  = predict_priority(priority_model,  text)
    sentiment, sent_conf = predict_with_confidence(sentiment_model, text)
    summary              = summarize(req.body)
    intent, method       = predict_intent(text)


    return FullAnalysisResponse(
        category=category,
        category_confidence=cat_conf,
        priority=priority,
        priority_confidence=pri_conf,
        sentiment=sentiment,
        sentiment_confidence=sent_conf,
        summary=summary,
        reply_intent=intent,
        intent_method=method,
    )
