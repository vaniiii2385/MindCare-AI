**Intern ID: CITS3842**

# 🧠 MindCare AI — Mental Health Assistant

An AI-powered mental health companion that analyzes emotions from text, tracks mood trends over time, offers context-aware wellness recommendations, and provides a conversational chat experience — with a built-in safety layer that detects distress signals and surfaces crisis support resources.

Built as an end-to-end NLP + data application combining transformer-based emotion recognition, an LLM-powered conversational layer, and interactive analytics.

---

## ✨ Features

- **Emotion Recognition** — Detects 7 core emotions (joy, sadness, anger, fear, disgust, surprise, neutral) from free-text journal entries and chat messages using a pretrained transformer model (Hugging Face `distilroberta`).
- **Journaling** — Write daily journal entries; each entry is automatically analyzed and stored with its detected emotion and confidence score.
- **Conversational Chat Assistant** — A chatbot interface powered by Google's Gemini API, with conversational memory and a rule-based fallback system if the API is temporarily unavailable.
- **Context-Aware Recommendations** — Detects the topic of an entry (career/exams, relationships, work stress, health) and tailors wellness suggestions accordingly, with a "give me another" option and a feedback loop (👍/👎).
- **Mood Trend Dashboard** — Interactive Plotly visualizations: mood trend over time (with rolling average smoothing), emotion distribution, and day-of-week mood patterns — all in plain, human-readable language rather than raw statistics.
- **Safety / Distress Flagging** — A dedicated pattern-matching layer that detects signs of real distress and overrides the normal recommendation flow with verified crisis support resources, instead of ever letting an LLM handle a sensitive moment unsupervised.
- **Persistent Storage** — All entries, emotion logs, recommendations, and feedback are stored in a local SQLite database.
- **Model Evaluation** — Includes a hand-curated evaluation set with accuracy, F1-score, and a confusion matrix to validate the emotion classifier's real-world performance rather than assuming it out of the box.

---

## 🛠️ Tech Stack

| Category | Tools |
|---|---|
| Language | Python |
| NLP / ML | Hugging Face Transformers, NLTK, Scikit-learn |
| Generative AI | Google Gemini API |
| Data | Pandas, NumPy |
| Visualization | Plotly |
| Web App | Streamlit |
| Database | SQLite |

---

## 🏗️ Architecture Overview

```
User Input (Journal / Chat)
        │
        ▼
Emotion Detection (Hugging Face transformer)
        │
        ▼
Safety Check (pattern-based distress detection)
        │
    ┌───┴────┐
    │         │
 Flagged   Not Flagged
    │         │
    ▼         ▼
Support    Context Detection → Gemini API (or rule-based fallback)
Resources        │
                 ▼
         Recommendation / Chat Reply
                 │
                 ▼
         SQLite (persisted) → Dashboard Analytics
```

---

## 📂 Project Structure

```
mental-health-assistant/
├── src/
│   ├── preprocessing.py       # NLTK text cleaning pipeline
│   ├── emotion_detector.py    # Hugging Face emotion classification
│   ├── database.py            # SQLite schema + connection
│   ├── db_operations.py       # DB read/write helper functions
│   ├── analytics.py           # Pandas aggregation for the dashboard
│   ├── recommendations.py     # Context detection + rule-based suggestions
│   ├── safety_check.py        # Distress pattern detection
│   ├── gemini_chat.py         # Gemini API integration
│   ├── chat_responder.py      # Conversational response composition
│   └── evaluate_model.py      # Model evaluation (accuracy, F1, confusion matrix)
├── app.py                     # Streamlit application
├── requirements.txt
├── .env                       # API keys (not committed)
└── README.md
```

---

## 🚀 Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/vaniiii2385/MindCare-AI.git
   cd MindCare-AI
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Gemini API key**
   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_key_here
   ```
   Get a free key at [Google AI Studio](https://aistudio.google.com/apikey).

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

---

## 📊 Model Evaluation

The emotion classifier was evaluated on a hand-curated, balanced test set spanning all 7 emotion categories. Metrics (accuracy, weighted F1-score, and a confusion matrix) are generated via:
```bash
python -m src.evaluate_model
```

---

## ⚠️ Disclaimer

This project is a personal/academic portfolio application and is **not a substitute for professional mental health care**. If you or someone you know is in distress, please reach out to a licensed professional or a crisis helpline.

---

## 📌 Notes

- The emotion model occasionally misclassifies short, casually-phrased negative statements (a known limitation of general-purpose transformer classifiers on informal text); a lightweight override layer partially mitigates this.
- The conversational layer uses Google's Gemini API with a rule-based fallback to ensure the app remains functional even if the API is temporarily rate-limited or unavailable.