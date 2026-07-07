import random
from src.recommendations import get_recommendation, detect_context
from src.safety_check import needs_support_resources, SUPPORT_RESOURCES_INDIA

# Multiple openers per emotion so it doesn't repeat the exact same line every time
REFLECTIVE_OPENERS = {
    "joy": [
        "That's genuinely great to hear.",
        "That's wonderful, I'm happy for you.",
        "Love to hear that.",
    ],
    "sadness": [
        "That sounds really heavy to carry.",
        "That sounds like a lot to deal with.",
        "I hear you, that sounds tough.",
    ],
    "anger": [
        "That sounds frustrating.",
        "That would annoy me too, honestly.",
        "That sounds like a lot to be angry about.",
    ],
    "fear": [
        "That sounds like a lot of uncertainty to sit with.",
        "That sounds nerve-wracking.",
        "I can see why that would worry you.",
    ],
    "disgust": [
        "That sounds like it really didn't sit right with you.",
        "That sounds unpleasant to deal with.",
    ],
    "surprise": [
        "That sounds like it caught you off guard.",
        "Wow, that's unexpected.",
    ],
    "neutral": [
        "Thanks for sharing that.",
        "Got it, thanks for telling me.",
    ],
}

# Gentle follow-up questions asked on the FIRST message about a topic,
# before jumping to advice — makes it feel like the bot is actually
# listening, not just dispensing tips immediately.
FOLLOW_UP_QUESTIONS = {
    "career_exam": "What's feeling like the hardest part of it right now?",
    "relationships": "Do you want to talk about what happened?",
    "work_stress": "What's been the biggest source of the pressure lately?",
    "health": "How long has this been going on?",
    "general": "Do you want to tell me a bit more about what's going on?",
}

# Very short/vague messages that shouldn't be treated as a new topic
CONTINUATION_PHRASES = {"what", "what?", "idk", "i don't know", "hm", "hmm", "ok", "okay", "yeah", "no"}


def _pick_opener(emotion: str, last_opener: str = None) -> str:
    options = REFLECTIVE_OPENERS.get(emotion, REFLECTIVE_OPENERS["neutral"])
    if last_opener and len(options) > 1:
        options = [o for o in options if o != last_opener]
    return random.choice(options)


from src.gemini_chat import generate_chat_reply

def generate_chat_response(user_id, text, emotion_result, conversation_state, chat_history=None):
    primary_emotion = emotion_result["primary_emotion"]
    confidence = emotion_result["confidence"]

    if needs_support_resources(text, primary_emotion, confidence):
        return {
            "type": "support",
            "message": SUPPORT_RESOURCES_INDIA["message"],
            "resources": SUPPORT_RESOURCES_INDIA["resources"],
            "conversation_state": conversation_state,
        }

    try:
        reply = generate_chat_reply(text, primary_emotion, chat_history or [])
    except Exception:
        # Fallback to rule-based system if Gemini fails/rate-limited
        opener = _pick_opener(primary_emotion, conversation_state.get("last_opener"))
        suggestion = get_recommendation(primary_emotion, confidence, text=text)
        reply = f"{opener} {suggestion}"

    return {
        "type": "normal",
        "message": reply,
        "emotion": primary_emotion,
        "confidence": confidence,
        "conversation_state": conversation_state,  # keep simple for now with Gemini path
    }