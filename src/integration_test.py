from src.emotion_detector import EmotionDetector
from src.database import create_default_user
from src.db_operations import save_journal_entry, save_emotion_log, get_mood_history

def run_integration_test():
    print("Loading emotion model...")
    detector = EmotionDetector()

    uid = create_default_user()
    print(f"Using user_id: {uid}")

    test_entries = [
        "I finally finished my project and I'm so proud of myself.",
        "I've been so overwhelmed with deadlines this week.",
        "Nothing feels worth doing anymore, I'm just tired all the time.",
    ]

    for text in test_entries:
        # Step 1: detect emotion
        result = detector.detect(text)

        # Step 2: save the raw entry
        entry_id = save_journal_entry(uid, text)

        # Step 3: save the emotion result, linked to that entry
        save_emotion_log(entry_id, result)

        print(f"\nSaved entry_id={entry_id} | emotion={result['primary_emotion']} ({result['confidence']})")

    # Step 4: read everything back from the DB
    print("\n--- Full Mood History from DB ---")
    history = get_mood_history(uid)
    for h in history:
        print(f"[{h['timestamp']}] {h['emotion']} ({h['confidence']}) — \"{h['text'][:50]}...\"")


if __name__ == "__main__":
    run_integration_test()