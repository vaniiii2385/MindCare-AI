import pandas as pd
from src.db_operations import get_mood_history

# Consistent emotion → numeric score mapping (for trend lines)
# Higher = more positive
EMOTION_VALENCE = {
    "joy": 3,
    "surprise": 1,
    "neutral": 0,
    "fear": -1,
    "disgust": -2,
    "anger": -2,
    "sadness": -3
}

EMOTION_COLORS = {
    "joy": "#FFD93D",
    "surprise": "#6BCBFF",
    "neutral": "#B0B0B0",
    "fear": "#9B59B6",
    "disgust": "#7FB069",
    "anger": "#FF6B6B",
    "sadness": "#4A90D9"
}


def get_mood_dataframe(user_id: int) -> pd.DataFrame:
    """
    Pulls mood history from DB and returns a clean Pandas DataFrame
    ready for analysis/plotting.
    """
    history = get_mood_history(user_id)

    if not history:
        return pd.DataFrame()

    df = pd.DataFrame(history)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["date"] = df["timestamp"].dt.date
    df["day_of_week"] = df["timestamp"].dt.day_name()
    df["valence"] = df["emotion"].map(EMOTION_VALENCE)

    return df


def get_emotion_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Returns emotion counts and percentages — feeds the pie/bar chart."""
    if df.empty:
        return pd.DataFrame()

    counts = df["emotion"].value_counts().reset_index()
    counts.columns = ["emotion", "count"]
    counts["percentage"] = (counts["count"] / counts["count"].sum() * 100).round(1)
    return counts


def get_daily_mood_trend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Averages valence per day — feeds the mood trend line chart.
    If multiple entries exist on the same day, they're averaged.
    """
    if df.empty:
        return pd.DataFrame()

    daily = df.groupby("date").agg(
        avg_valence=("valence", "mean"),
        entry_count=("valence", "count")
    ).reset_index()
    return daily


def get_rolling_average(daily_df: pd.DataFrame, window: int = 3) -> pd.DataFrame:
    """Smooths the trend line with a rolling average (shows Pandas skill)."""
    if daily_df.empty:
        return daily_df

    daily_df = daily_df.copy()
    daily_df["rolling_avg"] = daily_df["avg_valence"].rolling(window=window, min_periods=1).mean()
    return daily_df


def get_day_of_week_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """Average valence by day of week — reveals patterns like 'Sundays are tough'."""
    if df.empty:
        return pd.DataFrame()

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pattern = df.groupby("day_of_week")["valence"].mean().reindex(order).reset_index()
    pattern.columns = ["day_of_week", "avg_valence"]
    return pattern.dropna()


def get_summary_stats(df: pd.DataFrame) -> dict:
    """Quick stats for dashboard headline cards."""
    if df.empty:
        return {}

    most_common = df["emotion"].mode()[0] if not df.empty else "N/A"

    return {
        "total_entries": len(df),
        "avg_valence": round(df["valence"].mean(), 2),
        "most_common_emotion": most_common,
        "days_tracked": df["date"].nunique(),
    }

def generate_insights(df: pd.DataFrame, daily_df: pd.DataFrame) -> list[str]:
    """
    Converts raw stats into plain-English, human-readable insights.
    This is what makes the dashboard feel 'smart' instead of just showing numbers.
    """
    insights = []

    if df.empty or len(df) < 2:
        return ["Keep journaling — insights will appear once you have a few more entries."]

    # Trend direction (comparing first half vs second half of entries)
    if len(daily_df) >= 3:
        recent_avg = daily_df["avg_valence"].tail(3).mean()
        earlier_avg = daily_df["avg_valence"].head(max(len(daily_df) - 3, 1)).mean()

        if recent_avg > earlier_avg + 0.5:
            insights.append("📈 Your mood has been trending **upward** over your recent entries — nice progress.")
        elif recent_avg < earlier_avg - 0.5:
            insights.append("📉 Your mood has dipped a bit in your recent entries. Might be worth a check-in with yourself.")
        else:
            insights.append("➡️ Your mood has been fairly **stable** recently.")

    # Most common emotion
    most_common = df["emotion"].mode()[0]
    pct = (df["emotion"] == most_common).mean() * 100
    insights.append(f"🎭 **{most_common.capitalize()}** shows up most often in your entries ({pct:.0f}% of the time).")

    # Best/worst day of week
    dow_pattern = get_day_of_week_pattern(df)
    if not dow_pattern.empty and len(dow_pattern) >= 3:
        best_day = dow_pattern.loc[dow_pattern["avg_valence"].idxmax(), "day_of_week"]
        worst_day = dow_pattern.loc[dow_pattern["avg_valence"].idxmin(), "day_of_week"]
        if best_day != worst_day:
            insights.append(f"🌟 **{best_day}s** tend to be your best days, while **{worst_day}s** tend to be tougher.")

    # Consistency
    days_tracked = df["date"].nunique()
    total_entries = len(df)
    if total_entries >= 5:
        insights.append(f"✍️ You've journaled **{total_entries} times** across **{days_tracked} days** — keep it up!")

    return insights


def get_mood_label(valence: float) -> str:
    """Converts a numeric valence score into a human-readable mood label."""
    if valence >= 2:
        return "Great 😊"
    elif valence >= 0.5:
        return "Good 🙂"
    elif valence >= -0.5:
        return "Neutral 😐"
    elif valence >= -2:
        return "Low 😔"
    else:
        return "Struggling 😢"

if __name__ == "__main__":
    df = get_mood_dataframe(1)
    print("Mood DataFrame:\n", df)
    print("\nEmotion Distribution:\n", get_emotion_distribution(df))
    print("\nDaily Trend:\n", get_daily_mood_trend(df))
    print("\nSummary Stats:\n", get_summary_stats(df))