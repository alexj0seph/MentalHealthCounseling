import pandas as pd
import re
import random
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==================================================
# PATH SETUP
# ==================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "counselchat-data.csv")

# ==================================================
# CONSTANTS
# ==================================================
MAX_HISTORY = 2
TOP_K = 5
SIM_THRESHOLD = 0.15

GREETINGS = {
    "hi", "hello", "hey",
    "good morning", "good afternoon", "good evening"
}

GREETING_REPLIES = (
    "Hello! I'm here to listen. How are you feeling today?",
    "Hi 🙂 You can talk to me about anything.",
    "Hey! I'm glad you reached out.",
    "Hello! What’s been on your mind lately?"
)

# ---------------- SAFETY & INTENT ----------------
VIOLENCE_KEYWORDS = {
    "kill", "murder", "stab", "shoot", "attack",
    "hurt someone", "bomb", "knife", "gun"
}

DISTRESS_KEYWORDS = {
    "sad", "depressed", "hopeless", "lonely",
    "cry", "tired", "worthless", "empty"
}

# ==================================================
# PRE-COMPILED REGEX
# ==================================================
HTML_TAG_RE = re.compile(r"<.*?>")

# ==================================================
# HELPERS
# ==================================================
def clean_html(text: str) -> str:
    text = HTML_TAG_RE.sub("", str(text))
    return text.replace("&nbsp;", " ").strip()

def normalize(text: str) -> str:
    return text.lower().strip()

def handle_greeting(text: str):
    text = normalize(text)
    for g in GREETINGS:
        if g in text:
            return random.choice(GREETING_REPLIES)
    return None

def detect_intent(text: str) -> str:
    text = normalize(text)
    if any(k in text for k in VIOLENCE_KEYWORDS):
        return "violence"
    if any(k in text for k in DISTRESS_KEYWORDS):
        return "distress"
    return "general"

# ==================================================
# LOAD DATASET (ONCE)
# ==================================================
data = pd.read_csv(CSV_PATH)

question_col = next(col for col in data.columns if "question" in col.lower())
answer_col = next(col for col in data.columns if "answer" in col.lower())

data[question_col] = data[question_col].map(clean_html)
data[answer_col] = data[answer_col].map(clean_html)

data = data[
    (data[question_col] != "") &
    (data[answer_col] != "")
]

questions = data[question_col].tolist()
answers = data[answer_col].tolist()

# ==================================================
# TF-IDF MODEL
# ==================================================
vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    max_features=12000
)

question_vectors = vectorizer.fit_transform(questions)

# ==================================================
# MEMORY (GLOBAL – DEMO)
# ==================================================
conversation_history = []
last_answer = ""

# ==================================================
# CHATBOT FUNCTION
# ==================================================
def chatbot_reply(user_input: str) -> str:
    global last_answer

    if not user_input.strip():
        return "I'm here whenever you feel like talking."

    # ---- Greeting
    greeting = handle_greeting(user_input)
    if greeting:
        conversation_history.append(user_input)
        return greeting

    # ---- Intent detection
    intent = detect_intent(user_input)

    # ---- Violence safety
    if intent == "violence":
        return (
            "I can’t help with harming someone. "
            "It sounds like you’re feeling very overwhelmed or angry. "
            "Let’s pause for a moment — what happened?"
        )

    # ---- Store context
    conversation_history.append(user_input)
    recent_input = " ".join(conversation_history[-MAX_HISTORY:])

    # ---- Similarity search
    user_vec = vectorizer.transform([recent_input])
    similarities = cosine_similarity(user_vec, question_vectors)[0]

    top_indices = similarities.argsort()[-TOP_K:][::-1]

    for idx in top_indices:
        if similarities[idx] >= SIM_THRESHOLD:
            answer = answers[idx]
            if answer != last_answer:
                last_answer = answer
                return answer

    # ---- Smart fallback (VARIES)
    if intent == "distress":
        fallback = random.choice([
            "I’m really sorry you’re feeling this way. Want to tell me what’s been hurting?",
            "That sounds heavy. When did these feelings start?",
            "I’m here with you. What’s been the hardest part lately?"
        ])
    else:
        fallback = random.choice([
            "Can you tell me a little more?",
            "I’m listening — go on.",
            "What do you think matters most right now?"
        ])

    last_answer = fallback
    return fallback
