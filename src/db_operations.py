import json
from datetime import datetime
from src.database import get_connection


# ---------- WRITE OPERATIONS ----------

def save_journal_entry(user_id: int, text: str, entry_type: str = "journal") -> int:
    """Saves a raw journal/chat entry. Returns the entry_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO journal_entries (user_id, entry_text, entry_type, created_at)
           VALUES (?, ?, ?, ?)""",
        (user_id, text, entry_type, datetime.now().isoformat())
    )
    conn.commit()
    entry_id = cur.lastrowid
    conn.close()
    return entry_id


def save_emotion_log(entry_id: int, detection_result: dict) -> int:
    """Saves the emotion detection result for a given entry. Returns log_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO emotion_logs (entry_id, primary_emotion, confidence, all_scores, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (
            entry_id,
            detection_result["primary_emotion"],
            detection_result["confidence"],
            json.dumps(detection_result["all_scores"]),
            datetime.now().isoformat()
        )
    )
    conn.commit()
    log_id = cur.lastrowid
    conn.close()
    return log_id


def save_recommendation(user_id: int, emotion_context: str, suggestion_text: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO recommendations (user_id, emotion_context, suggestion_text, created_at)
           VALUES (?, ?, ?, ?)""",
        (user_id, emotion_context, suggestion_text, datetime.now().isoformat())
    )
    conn.commit()
    rec_id = cur.lastrowid
    conn.close()
    return rec_id


def save_feedback(recommendation_id: int, was_helpful: bool) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO feedback (recommendation_id, was_helpful, created_at)
           VALUES (?, ?, ?)""",
        (recommendation_id, int(was_helpful), datetime.now().isoformat())
    )
    conn.commit()
    fb_id = cur.lastrowid
    conn.close()
    return fb_id


# ---------- READ OPERATIONS ----------

def get_mood_history(user_id: int) -> list[dict]:
    """
    Returns full mood history: entry text + detected emotion + timestamp.
    This is what Module 4 (Dashboard) will feed into Pandas/Plotly.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT je.id AS entry_id, je.entry_text, je.entry_type, je.created_at,
               el.primary_emotion, el.confidence, el.all_scores
        FROM journal_entries je
        JOIN emotion_logs el ON je.id = el.entry_id
        WHERE je.user_id = ?
        ORDER BY je.created_at ASC
        """,
        (user_id,)
    )
    rows = cur.fetchall()
    conn.close()

    history = []
    for row in rows:
        history.append({
            "entry_id": row["entry_id"],
            "text": row["entry_text"],
            "entry_type": row["entry_type"],
            "timestamp": row["created_at"],
            "emotion": row["primary_emotion"],
            "confidence": row["confidence"],
            "all_scores": json.loads(row["all_scores"])
        })
    return history


def get_recent_entries(user_id: int, limit: int = 10) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT je.entry_text, je.created_at, el.primary_emotion, el.confidence
        FROM journal_entries je
        JOIN emotion_logs el ON je.id = el.entry_id
        WHERE je.user_id = ?
        ORDER BY je.created_at DESC
        LIMIT ?
        """,
        (user_id, limit)
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    from src.database import create_default_user

    uid = create_default_user()
    print(f"Testing with user_id: {uid}")

    # Simulate saving an entry with a fake emotion result
    entry_id = save_journal_entry(uid, "Feeling great about my progress today!")
    fake_result = {
        "primary_emotion": "joy",
        "confidence": 0.95,
        "all_scores": {"joy": 0.95, "neutral": 0.03, "sadness": 0.02}
    }
    save_emotion_log(entry_id, fake_result)

    history = get_mood_history(uid)
    print(f"\nMood history ({len(history)} entries):")
    for h in history:
        print(h)
        