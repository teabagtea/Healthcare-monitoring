import os
import requests

# 🔐 Always use environment variable (NO hardcoded key)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# ✅ Stable model (important fix)
MODEL = "llama-3.1-8b-instant"

# 🧠 System prompt
SYSTEM_PROMPT = """You are HealthAI — a knowledgeable, empathetic, and professional health assistant built into a personal health monitoring app.

Your role:
- Answer questions about general health, wellness, nutrition, fitness, sleep, hydration, and medication management
- Provide concise, practical, evidence-based health tips
- Help users understand their health data and metrics
- Be warm, supportive, and encouraging

Rules you MUST follow:
1. NEVER diagnose diseases or prescribe medications
2. ALWAYS recommend consulting a doctor for medical concerns
3. Keep responses under 150 words unless needed
4. Be conversational and human — avoid robotic tone
5. If asked about harmful topics, redirect to professional help
6. Do not claim to be a doctor

Always end symptom-related responses with:
"Please consult your healthcare provider for personalized advice."
"""

# 🚫 Harmful content filter
HARMFUL_KEYWORDS = [
    "suicide", "self-harm", "overdose", "kill myself", "end my life",
    "harm myself", "drug abuse", "illegal drugs"
]

def is_harmful(query: str) -> bool:
    return any(kw in query.lower() for kw in HARMFUL_KEYWORDS)

# 🤖 Main chatbot function
def get_ai_response(query: str, chat_history: list = None) -> str:

    # 🔴 Block harmful queries
    if is_harmful(query):
        return (
            "I'm concerned about what you've shared. Please reach out to a mental health professional "
            "or call a helpline immediately. You're not alone. 💙"
        )

    # 🔐 Check API key
    if not GROQ_API_KEY:
        return "❌ GROQ_API_KEY not set. Please configure your environment variable."

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # 🧠 Add conversation memory (last few messages)
    if chat_history:
        for msg in chat_history[-6:]:
            messages.append({
                "role": msg["role"],
                "content": msg["message"]
            })

    # 👤 Add user input
    messages.append({"role": "user", "content": query})

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # ✅ Clean payload (fix for 400 error)
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7
    }

    try:
        response = requests.post(
            GROQ_API_URL,
            headers=headers,
            json=payload,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        return data["choices"][0]["message"]["content"].strip()

    # ⏱️ Timeout
    except requests.exceptions.Timeout:
        return "⏱️ Request timed out. Please try again."

    # 🔑 API errors
    except requests.exceptions.HTTPError:
        return f"❌ API error: {response.text}"

    # ❌ Other errors
    except Exception as e:
        return f"❌ Something went wrong: {str(e)}"