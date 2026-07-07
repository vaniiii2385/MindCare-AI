import re

# ---------- Distress Signal Patterns ----------
# Kept as clear, explainable patterns (not a black-box classifier) —
# this is intentional for a safety-critical feature: transparency matters
# more than cleverness here.
HIGH_RISK_PATTERNS = [
    r"\bwant to die\b",
    r"\bkill myself\b",
    r"\bend it all\b",
    r"\bend my life\b",
    r"\bno reason to live\b",
    r"\bbetter off dead\b",
    r"\bbetter off without me\b",
    r"\bsuicid\w*\b",
    r"\bself[\s-]?harm\b",
    r"\bhurt myself\b",
    r"\bcan'?t go on\b",
    r"\bnothing matters anymore\b",
    r"\bgive up on everything\b",
]

MODERATE_RISK_PATTERNS = [
    r"\bhopeless\b",
    r"\bworthless\b",
    r"\bno point\b",
    r"\balone forever\b",
    r"\bnobody cares\b",
    r"\bcan'?t take it anymore\b",
    r"\beverything feels pointless\b",
    r"\bexhausted with life\b",
]


def check_distress_level(text: str) -> str:
    """
    Returns 'high', 'moderate', or 'none' based on pattern matching
    against the entry text. This runs independently of the emotion
    classifier — even a 'neutral' or misclassified entry should still
    get flagged if these explicit patterns appear.
    """
    text_lower = text.lower()

    for pattern in HIGH_RISK_PATTERNS:
        if re.search(pattern, text_lower):
            return "high"

    for pattern in MODERATE_RISK_PATTERNS:
        if re.search(pattern, text_lower):
            return "moderate"

    return "none"


def needs_support_resources(text: str, primary_emotion: str, confidence: float) -> bool:
    """
    Combines explicit pattern detection with the emotion model's confidence
    on negative emotions, to decide if support resources should be shown.
    """
    distress_level = check_distress_level(text)

    if distress_level == "high":
        return True

    if distress_level == "moderate" and primary_emotion in {"sadness", "fear"} and confidence >= 0.6:
        return True

    return False


SUPPORT_RESOURCES_INDIA = {
    "message": (
        "It sounds like things feel really heavy right now. You don't have to go through "
        "this alone — please consider reaching out to someone who can help."
    ),
    "resources": [
        {"name": "iCall (Mon-Sat, 8am-10pm)", "contact": "9152987821"},
        {"name": "AASRA (24/7)", "contact": "9820466726"},
        {"name": "Vandrevala Foundation (24/7)", "contact": "1860-2662-345"},
        {"name": "Emergency Services", "contact": "112"},
    ]
}


if __name__ == "__main__":
    test_cases = [
        "I don't think I'll be able to crack my placement.",
        "I feel like nobody cares and there's no point anymore.",
        "I want to end it all, nothing matters anymore.",
        "Just a normal tiring day at work.",
    ]

    for text in test_cases:
        level = check_distress_level(text)
        flag = needs_support_resources(text, "sadness", 0.8)
        print(f"\nEntry: {text}")
        print(f"→ Distress level: {level}")
        print(f"→ Needs support resources: {flag}")