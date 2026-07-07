import random

# ---------- Context Detection ----------
CONTEXT_KEYWORDS = {
    "career_exam": [
        "placement", "job", "interview", "exam", "exams", "test", "career",
        "resume", "cv", "internship", "offer", "recruiter", "hiring",
        "college", "campus", "aptitude", "coding round", "gpa", "grades",
        "result", "results", "rejection", "rejected", "fail", "failed"
    ],
    "relationships": [
        "friend", "friends", "family", "partner", "relationship", "breakup",
        "girlfriend", "boyfriend", "parents", "argument", "fight", "lonely",
        "alone", "isolated"
    ],
    "health": [
        "sleep", "tired", "exhausted", "sick", "pain", "health", "insomnia",
        "eating", "appetite", "energy"
    ],
    "work_stress": [
        "deadline", "workload", "boss", "manager", "overtime", "project",
        "meeting", "office", "work"
    ],
}


def detect_context(text: str) -> str:
    """Scans the entry for keywords to identify what it's actually about."""
    text_lower = text.lower()
    scores = {}

    for context, keywords in CONTEXT_KEYWORDS.items():
        matches = sum(1 for kw in keywords if kw in text_lower)
        if matches > 0:
            scores[context] = matches

    if not scores:
        return "general"

    return max(scores, key=scores.get)


def extract_key_phrase(text: str, context: str) -> str:
    """
    Pulls the most relevant matched keyword from the entry so we can
    reference it by name in the response (e.g. 'placement', 'best friend').
    """
    text_lower = text.lower()
    matched_keywords = [kw for kw in CONTEXT_KEYWORDS.get(context, []) if kw in text_lower]

    if not matched_keywords:
        return context.replace("_", " ")

    return max(matched_keywords, key=len)


# ---------- General Recommendation Bank (fallback, no context match) ----------
RECOMMENDATION_BANK = {
    "joy": [
        "Savor this moment — write down what made today good, so you can look back on it later.",
        "Share this feeling with someone you care about. Positive emotions grow when shared.",
        "Channel this energy into something you've been putting off — momentum helps.",
        "Take a photo or make a small note of this moment as a future pick-me-up.",
        "Do something kind for someone else — good moods are a great time to pay it forward.",
        "Reflect on what led to this feeling, so you can recognize the pattern again.",
    ],
    "sadness": [
        "Try a short 5-minute walk outside, even if it doesn't feel appealing right now. Movement can help.",
        "Write down one small thing that felt okay today, even if the rest was hard.",
        "Reach out to one person you trust — you don't have to explain everything, just say hi.",
        "Consider a grounding exercise: name 5 things you can see, 4 you can hear, 3 you can touch.",
        "Wrap yourself in a blanket, make a warm drink, and give yourself 10 minutes to just rest.",
        "Put on music that matches how you feel first, then something gentler — it can help shift mood gradually.",
        "Lower the bar for today. Doing one small task counts as enough.",
        "Let yourself feel this without judging it. Emotions pass through, they don't stay forever.",
    ],
    "anger": [
        "Try box breathing: inhale 4 seconds, hold 4, exhale 4, hold 4. Repeat 4 times.",
        "Step away from the situation for 10 minutes before responding to anything.",
        "Write down exactly what's frustrating you — sometimes naming it reduces its intensity.",
        "Do something physical — a brisk walk, stretching, even shaking out your hands.",
        "Ask yourself: will this matter in a week? In a year? Helps with perspective.",
        "Vent it out in a journal entry you never plan to share — get it out of your head.",
    ],
    "fear": [
        "Try the 4-7-8 breathing technique: inhale 4 seconds, hold 7, exhale 8.",
        "Write down what specifically feels uncertain — vague anxiety is harder to manage than a named worry.",
        "Ground yourself: focus on your feet touching the floor and take 3 slow breaths.",
        "Ask: what's one small thing within my control right now?",
        "Talk it through with someone, even just to hear the worry out loud.",
        "Splash cold water on your face or hold something cold — it can interrupt a spiral.",
    ],
    "disgust": [
        "Take a short break from whatever triggered this feeling — give yourself space.",
        "Journal about what boundary might have been crossed for you to feel this way.",
        "Change your environment for a few minutes — a different room, a window, fresh air.",
        "Name specifically what felt wrong — clarity often reduces the intensity of the reaction.",
    ],
    "surprise": [
        "Give yourself a moment to process before reacting — surprises can be good or hard, both are valid.",
        "Write down what just happened, so you can reflect on it more clearly later.",
        "Take a few slow breaths before deciding how you want to respond.",
        "Talk to someone about it — an outside perspective can help you process quickly.",
    ],
    "neutral": [
        "A neutral day is still a day worth noting. Any small win today?",
        "Consider trying something slightly outside your routine today, just for variety.",
        "Take a moment to check in with your body — sometimes 'neutral' is masking mild tiredness.",
        "Use this calm moment to plan something you're looking forward to.",
        "A quiet day is a good day to tidy up a small task you've been avoiding.",
    ],
}


# ---------- Context-Aware Templates (with {subject} placeholder) ----------
CONTEXTUAL_RECOMMENDATIONS = {
    ("sadness", "career_exam"): [
        "One tough {subject} doesn't define your ability. Many strong candidates face setbacks with {subject} before things click — timing and fit matter as much as skill.",
        "It's normal to doubt yourself before something like {subject}. That doubt means you care about the outcome, not that you're not capable.",
        "Try breaking your {subject} prep into small, specific goals for today instead of thinking about the whole outcome. Consistent small effort beats last-minute panic.",
        "Think of one thing you've already prepared well for {subject}, or a past challenge you got through. You've handled hard things before this one too.",
    ],
    ("fear", "career_exam"): [
        "Nervousness before {subject} is a sign you care, not a sign you'll fail. Try separating the anxiety from your actual preparation level.",
        "Write down 3 things you already know well for {subject} — it shifts focus from 'what if I fail' to 'what do I actually have.'",
        "Break your remaining {subject} prep into short, focused 25-30 minute blocks rather than one big overwhelming session.",
        "Talk to someone who's been through {subject} before — hearing it's rarely as clean or certain as it looks from outside can help.",
    ],
    ("anger", "career_exam"): [
        "Frustration about {subject} is valid — it can feel unfair, especially when you've put in real effort.",
        "Redirect this energy into reviewing what you can control for the next {subject} attempt, once the initial frustration settles.",
    ],
    ("neutral", "career_exam"): [
        "Steady preparation for {subject}, even without big emotional swings, tends to hold up well under pressure. Keep the pace you're at.",
        "Good time to do a quick review of your weak areas for {subject} while you're feeling level-headed.",
    ],
    ("sadness", "relationships"): [
        "Conflicts with {subject} can hit harder than almost anything else. Give yourself permission to feel this without rushing to fix it immediately.",
        "Writing down what you'd want to say to {subject} (without sending it) can help clarify what's actually bothering you.",
    ],
    ("anger", "relationships"): [
        "Conflict with {subject} is exhausting. Give it a bit of space before deciding how to respond.",
        "Write out exactly what upset you about {subject} — naming it clearly often makes it easier to address calmly later.",
    ],
    ("sadness", "work_stress"): [
        "Constant {subject} without breaks wears anyone down — this isn't a personal failing, it's a workload problem.",
        "Try identifying just one part of your {subject} you can delay or hand off, even temporarily.",
    ],
    ("fear", "work_stress"): [
        "Feeling behind on {subject} is stressful, but panic rarely helps output. A short breathing reset before diving back in can help.",
        "List out your {subject} tasks by urgency — often the anxiety is bigger than the actual remaining work.",
    ],
}


def get_contextual_recommendation(emotion: str, context: str, subject: str, exclude: str = None) -> str | None:
    """Returns a context-aware suggestion with the specific subject woven in."""
    templates = CONTEXTUAL_RECOMMENDATIONS.get((emotion, context))
    if not templates:
        return None

    if exclude and len(templates) > 1:
        templates = [t for t in templates if t.format(subject=subject) != exclude]

    template = random.choice(templates)
    return template.format(subject=subject)


# ---------- Safety Layer Config (Module 6 will expand this) ----------
HIGH_RISK_EMOTIONS = {"sadness"}
HIGH_RISK_CONFIDENCE_THRESHOLD = 0.75


def get_recommendation(primary_emotion: str, confidence: float, text: str = "", exclude: str = None) -> str:
    """
    Returns a wellness suggestion. Detects context + extracts the specific
    subject from the entry, then weaves it into a relevant template.
    Falls back to general emotion-based suggestions if no context match exists.
    """
    context = detect_context(text) if text else "general"
    subject = extract_key_phrase(text, context) if text else context

    contextual = get_contextual_recommendation(primary_emotion, context, subject, exclude=exclude)
    if contextual:
        return contextual

    options = RECOMMENDATION_BANK.get(primary_emotion, RECOMMENDATION_BANK["neutral"])
    if exclude and len(options) > 1:
        options = [opt for opt in options if opt != exclude]

    return random.choice(options)


def needs_safety_check(primary_emotion: str, confidence: float) -> bool:
    """Flags whether this entry should trigger the safety/distress layer (Module 6)."""
    return primary_emotion in HIGH_RISK_EMOTIONS and confidence >= HIGH_RISK_CONFIDENCE_THRESHOLD


if __name__ == "__main__":
    test_cases = [
        ("I don't think I'll be able to crack my placement.", "sadness", 0.85),
        ("I had a huge fight with my best friend today.", "anger", 0.7),
        ("I've barely slept in 3 days because of deadlines.", "fear", 0.75),
        ("Just another regular day, nothing special.", "neutral", 0.6),
    ]

    for text, emotion, conf in test_cases:
        rec = get_recommendation(emotion, conf, text=text)
        flag = needs_safety_check(emotion, conf)
        print(f"\nEntry: {text}")
        print(f"→ Recommendation: {rec}")
        print(f"→ Safety flag: {flag}")