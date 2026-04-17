# 💙 HealthAI — Smart Health Monitoring Assistant

A production-quality healthcare monitoring web app with AI chatbot, medication tracking, health analytics, and a beautiful SaaS-grade UI.

---

## 🗂️ Project Structure

```
healthai/
├── app.py                  ← Main Streamlit app (entry point)
├── requirements.txt
├── backend/
│   ├── database.py         ← SQLite CRUD operations
│   └── services.py         ← Business logic & insights
├── utils/
│   ├── chatbot.py          ← Groq API integration
│   └── reminders.py        ← Medication reminder logic
├── assets/
│   └── styles.css          ← Production CSS
└── data/
    └── health.db           ← Auto-created SQLite DB
```

---

## ⚡ Quick Start

### 1. Clone / Extract
```bash
cd healthai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run
```bash
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## 🔑 Login

Use the built-in demo account:
- **Username:** `demo`
- **Password:** `demo123`

Or create a new account from the Sign Up tab.

---

## 🤖 AI Chatbot (Groq)

The Groq API key is pre-configured in `utils/chatbot.py`.

To use your own key, either:
- Set env variable: `export GROQ_API_KEY=your_key_here`
- Or edit `GROQ_API_KEY` in `utils/chatbot.py`

**Model used:** `llama3-70b-8192` (fast, capable)

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 Auth | Login / Signup with SQLite |
| 💊 Medications | Add, view, delete. Due-soon alerts |
| 🏃 Health Tracking | Steps, calories, water, sleep — daily log |
| 📊 Dashboard | Live metrics, trends, progress bars |
| 📈 Analytics | Charts: steps, calories, water, sleep + distribution |
| 🤖 AI Chatbot | Groq LLaMA3 with chat bubbles UI |
| ⏰ Reminders | Auto-alerts 15 min before medication time |

---

## 🎨 Design

- **Font:** Plus Jakarta Sans + DM Sans (Google Fonts)
- **Colors:** White surface, Blue (#2196F3) accent, Light blue (#E3F2FD) secondary
- **Animations:** Login gradient, floating blobs, card hover, chat bubbles
- **Charts:** Plotly (interactive, styled)

---

## 🔒 Disclaimer

HealthAI is a wellness tool for informational purposes only. It is **not** a substitute for professional medical advice.
