from transformers import pipeline
from datetime import datetime
from src.preprocessing import light_clean


class EmotionDetector:
    # Phrases that the transformer model sometimes misreads as positive —
    # if these appear AND the model says "joy", we correct it.
    NEGATION_OVERRIDES = [
        "not feeling good", "not feeling well", "not okay", "not ok",
        "not fine", "not great", "don't feel good", "doesn't feel good"
    ]

    def __init__(self):
        self.classifier = pipeline(
            "text-classification",
            model="j-hartmann/emotion-english-distilroberta-base",
            top_k=None
        )

    def detect(self, text: str) -> dict:
        cleaned = light_clean(text)
        if not cleaned:
            return {"error": "Empty input"}

        results = self.classifier(cleaned)[0]
        results = sorted(results, key=lambda x: x["score"], reverse=True)

        result = {
            "text": text,
            "primary_emotion": results[0]["label"],
            "confidence": round(results[0]["score"], 4),
            "all_scores": {r["label"]: round(r["score"], 4) for r in results},
            "timestamp": datetime.now().isoformat()
        }

        result = self._apply_overrides(text, result)
        return result

    def _apply_overrides(self, text: str, result: dict) -> dict:
             """
            Small correction layer for known failure cases where the model
            misreads short negated phrases (e.g. 'not feeling good') as joy.
             """
             text_lower = text.lower()
             if any(phrase in text_lower for phrase in self.NEGATION_OVERRIDES) and result["primary_emotion"] == "joy":
              result["primary_emotion"] = "sadness"
              result["confidence"] = 0.6
        # Also correct the breakdown so it's consistent with the override
              result["all_scores"] = {
            "sadness": 0.6,
            "joy": 0.1,
            "neutral": 0.1,
            "fear": 0.05,
            "anger": 0.05,
            "disgust": 0.05,
            "surprise": 0.05,
        }
             return result

if __name__ == "__main__":
    detector = EmotionDetector()

    test_inputs = [
        "im not feeling good today",
        "I got the job offer today! I can't believe it.",
        "I've been feeling really anxious about my exams lately.",
        "Everything feels pointless right now, I don't know what to do.",
    ]

    for text in test_inputs:
        result = detector.detect(text)
        print(f"\nInput: {text}")
        print(f"→ Primary Emotion: {result['primary_emotion']} ({result['confidence']})")