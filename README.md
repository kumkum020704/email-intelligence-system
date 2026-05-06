# 📧 Email Intelligence System

A complete **ML-based email analysis tool** using traditional NLP and Machine Learning — **no LLM APIs** (no OpenAI, no Gemini, no Claude). Built with Python FastAPI backend and React frontend.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Category Classification** | Classifies emails into Work, Personal, Promotional, Spam, Support |
| **Priority Detection** | Binary classifier: Urgent vs Not Urgent |
| **Sentiment Analysis** | Detects Positive, Neutral, or Negative tone |
| **Extractive Summarizer** | Extracts top 2-3 sentences using word-frequency scoring |
| **Reply Intent Suggestion** | Suggests: Apology, Follow-up, Confirmation, Rejection, Request for more details, Thank you response |

---

## 🛠️ Tech Stack

**Backend**
- Python 3.8+
- FastAPI + Uvicorn
- scikit-learn (TF-IDF + Logistic Regression / Naive Bayes / Random Forest)
- NLTK (tokenization, stopword removal)
- pandas, numpy
- joblib (model persistence)
- matplotlib + seaborn (evaluation charts)

**Frontend**
- React 18 + Vite
- Vanilla CSS (dark glassmorphism theme)
- No component library dependencies

---

## 🧠 ML Approach

### Text Preprocessing Pipeline
1. Lowercase text
2. Remove URLs, email addresses, special characters
3. Remove English stopwords (NLTK)
4. Tokenize words
5. Combine subject (×2 weight) + body into single feature string

### TF-IDF Vectorization
- `max_features=5000`, `ngram_range=(1, 2)`, `sublinear_tf=True`
- Captures unigram + bigram patterns

### Models Trained

| Task | Input | Models Compared | Selection |
|---|---|---|---|
| Category | subject + body | LR, Naive Bayes, Random Forest | Best macro F1 |
| Priority | subject + body | Logistic Regression | — |
| Sentiment | subject + body | Logistic Regression | — |
| Reply Intent | subject + body | Logistic Regression + rule fallback | Conf. threshold |

### Extractive Summarizer (No LLM)
1. Sentence tokenize email body (`sent_tokenize`)
2. Compute normalized word frequencies
3. Score each sentence by average word frequency
4. Return top 3 sentences in original order

### Reply Intent Fallback
When ML model confidence < 40%, falls back to keyword-pattern rules:
- `sorry|apolog` → Apology
- `follow.?up|remind` → Follow-up
- `confirm|noted` → Confirmation
- etc.

---

## 📂 Project Structure

```
Email_classifier/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── train_model.py      # ML training pipeline
│   ├── preprocessing.py    # Text cleaning utilities
│   ├── summarizer.py       # Extractive summarizer
│   ├── setup.bat           # Windows one-click setup
│   ├── requirements.txt
│   ├── data/
│   │   ├── emails.csv          # Training dataset (200 rows)
│   │   └── generate_dataset.py # Dataset generator script
│   └── models/             # Saved .joblib models (after training)
│       ├── category_model.joblib
│       ├── priority_model.joblib
│       ├── sentiment_model.joblib
│       ├── intent_model.joblib
│       ├── metadata.joblib
│       └── *.png           # Evaluation charts
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── index.css
    │   ├── api/emailApi.js
    │   └── components/
    │       ├── EmailForm.jsx
    │       ├── ResultCards.jsx
    │       └── LoadingSpinner.jsx
    ├── index.html
    └── package.json
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.8+ installed (`py --version` to verify)
- Node.js 18+ installed (`node --version` to verify)

---

### Step 1 — Install Python Dependencies

```bash
cd Email_classifier/backend
py -3 -m pip install -r requirements.txt
```

---

### Step 2 — Generate Training Dataset

```bash
py -3 data/generate_dataset.py
```

This creates `backend/data/emails.csv` with 200 labelled email rows.

**To expand the dataset:** Open `generate_dataset.py` and add more entries to the `TEMPLATES` dictionary under any category. Each template is a tuple of `(subject, body, priority, sentiment, reply_intent)`.

---

### Step 3 — Train the Models

```bash
py -3 train_model.py
```

This will:
- Compare Logistic Regression, Naive Bayes, and Random Forest for category classification
- Print classification reports for all 4 tasks
- Save `.joblib` files to `backend/models/`
- Save confusion matrix charts to `backend/models/*.png`

Expected output includes accuracy/F1 scores like:
```
[OK] Best category model: Logistic Regression (F1=0.9250)
```

> **Windows shortcut:** Double-click `setup.bat` to run steps 1-3 automatically.

---

### Step 4 — Start the Backend

```bash
py -3 -m uvicorn app:app --reload --port 8000
```

Backend runs at: http://localhost:8000  
API docs available at: http://localhost:8000/docs

---

### Step 5 — Start the Frontend

In a new terminal:

```bash
cd Email_classifier/frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:5173

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Server + model status |
| `POST` | `/predict-category` | `{subject, body}` → `{category, confidence}` |
| `POST` | `/predict-priority` | `{subject, body}` → `{priority, confidence}` |
| `POST` | `/predict-sentiment` | `{subject, body}` → `{sentiment, confidence}` |
| `POST` | `/summarize` | `{body}` → `{summary}` |
| `POST` | `/analyze-email` | All 5 results in one call |

### Example `/analyze-email` Request

```json
{
  "subject": "Issue with my order ORD-4591",
  "body": "Hello, I placed an order last week and it has not arrived yet..."
}
```

### Example Response

```json
{
  "category": "Support",
  "category_confidence": 0.92,
  "priority": "Urgent",
  "priority_confidence": 0.85,
  "sentiment": "Negative",
  "sentiment_confidence": 0.78,
  "summary": "I placed an order last week and it has not arrived yet. The tracking page shows it is stuck at the warehouse.",
  "reply_intent": "Apology",
  "intent_method": "model"
}
```

---

## 📊 Model Evaluation

After training, evaluation charts are saved to `backend/models/`:
- `category_model_comparison.png` — F1 bar chart comparing all 3 category models
- `category_confusion_matrix.png` — Category confusion matrix
- `priority_confusion_matrix.png` — Priority confusion matrix
- `sentiment_confusion_matrix.png` — Sentiment confusion matrix
- `reply_intent_confusion_matrix.png` — Reply intent confusion matrix

Typical performance on 200-row dataset (80/20 split):

| Model | Accuracy | Macro F1 |
|---|---|---|
| Category | ~90% | ~0.90 |
| Priority | ~88% | ~0.87 |
| Sentiment | ~85% | ~0.84 |
| Reply Intent | ~82% | ~0.81 |

> **Note:** With a larger real-world dataset (1000+ rows), performance will improve significantly.

---

## 🔮 Future Improvements

1. **Larger dataset** — Integrate public datasets (Enron, SpamAssassin, TREC)
2. **BERT embeddings** — Replace TF-IDF with sentence-transformers for better representations
3. **Keyword highlighting** — Show which words drove the classification decision
4. **Email thread analysis** — Analyze entire conversation threads
5. **Export to CSV** — Let users download analysis results
6. **Batch analysis** — Upload CSV of emails and analyze all at once
7. **Model retraining API** — Add new labelled data via the UI and retrain on the fly
8. **Confidence calibration** — Use Platt scaling for better confidence estimates

---

## 📝 Interview Talking Points

- **Why TF-IDF?** Simple, interpretable, fast. Works well for bag-of-words classification.
- **Why compare 3 models?** Shows understanding of model selection — not just picking one arbitrarily.
- **Why extractive summarization?** Avoids hallucination risk; always returns sentences from the original email.
- **Why rule-based fallback for intent?** Defensive engineering — gracefully handles edge cases when the model is uncertain.
- **Why repeat subject in features?** Subject lines are shorter but information-dense; doubling them increases their TF-IDF weight.
