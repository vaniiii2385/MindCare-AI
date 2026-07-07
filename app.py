import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from src.emotion_detector import EmotionDetector
from src.database import create_default_user
from src.db_operations import (
    save_journal_entry, save_emotion_log, get_recent_entries,
    save_recommendation, save_feedback
)
from src.recommendations import get_recommendation
from src.safety_check import needs_support_resources, SUPPORT_RESOURCES_INDIA
from src.chat_responder import generate_chat_response
from src.analytics import (
    get_mood_dataframe, get_emotion_distribution, get_daily_mood_trend,
    get_rolling_average, get_day_of_week_pattern, get_summary_stats, EMOTION_COLORS,
    generate_insights, get_mood_label
)

# ---------- Page Config ----------
st.set_page_config(
    page_title="Mental Health Assistant",
    page_icon="🧠",
    layout="wide"
)

# ---------- Cached resources ----------
@st.cache_resource
def load_detector():
    return EmotionDetector()

@st.cache_resource
def get_user_id():
    return create_default_user()

detector = load_detector()
user_id = get_user_id()

EMOTION_EMOJI = {
    "joy": "😊", "sadness": "😢", "anger": "😠", "fear": "😨",
    "disgust": "🤢", "surprise": "😲", "neutral": "😐"
}

ENTRY_COLORS = {
    "joy": "#FFD93D", "sadness": "#4A90D9", "anger": "#FF6B6B",
    "fear": "#9B59B6", "disgust": "#7FB069", "surprise": "#6BCBFF", "neutral": "#B0B0B0"
}

# ---------- Session State Defaults ----------
if "current_recommendation" not in st.session_state:
    st.session_state.current_recommendation = None
if "current_recommendation_id" not in st.session_state:
    st.session_state.current_recommendation_id = None
if "current_emotion_context" not in st.session_state:
    st.session_state.current_emotion_context = None
if "current_entry_text" not in st.session_state:
    st.session_state.current_entry_text = ""
if "feedback_given" not in st.session_state:
    st.session_state.feedback_given = False
if "needs_support" not in st.session_state:
    st.session_state.needs_support = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "conversation_state" not in st.session_state:
    st.session_state.conversation_state = {"last_context": None, "topic_turn_count": 0, "last_opener": None}


# ---------- Sidebar ----------
with st.sidebar:
    st.title("🧠 Mind Companion")
    st.caption("Your personal wellness assistant")
    st.divider()

    sidebar_df = get_mood_dataframe(user_id)
    if not sidebar_df.empty:
        sidebar_stats = get_summary_stats(sidebar_df)
        st.metric("Days Tracked", sidebar_stats["days_tracked"])
        st.metric("Total Check-ins", sidebar_stats["total_entries"])
        latest_emotion = sidebar_df.iloc[-1]["emotion"]
        st.write(f"**Last logged mood:** {EMOTION_EMOJI.get(latest_emotion, '')} {latest_emotion.capitalize()}")
    else:
        st.info("Start journaling or chatting to see your stats here.")

    st.divider()
    st.caption("💙 If you're in distress, please reach out to a real person or helpline — this app is a support tool, not a replacement for professional care.")

# ---------- Header ----------
st.markdown(
    "<h1 style='margin-bottom:0;'>🧠 Mind Companion</h1>"
    "<p style='color:gray; margin-top:0;'>Understand your emotions. Track your journey. Feel supported.</p>",
    unsafe_allow_html=True
)

tab1, tab2 = st.tabs(["📝 Journal & Chat", "📊 Dashboard"])

# ============ TAB 1: JOURNAL & CHAT ============
with tab1:
    st.subheader("📝 Write a Journal Entry")
    journal_text = st.text_area(
        "What's on your mind today?",
        height=150,
        placeholder="Type freely — there's no wrong way to journal..."
    )

    if st.button("Analyze & Save", type="primary"):
        if not journal_text.strip():
            st.warning("Please write something before saving.")
        else:
            with st.spinner("Analyzing your emotions..."):
                result = detector.detect(journal_text)
                entry_id = save_journal_entry(user_id, journal_text)
                save_emotion_log(entry_id, result)

            emoji = EMOTION_EMOJI.get(result["primary_emotion"], "")
            st.success(f"Entry saved! Detected emotion: **{result['primary_emotion'].capitalize()}** {emoji} "
                        f"({result['confidence']*100:.1f}% confidence)")

            with st.expander("See full emotion breakdown"):
                for emotion, score in result["all_scores"].items():
                    st.write(f"{EMOTION_EMOJI.get(emotion, '')} {emotion.capitalize()}: {score*100:.1f}%")
                    st.progress(score)

            flagged = needs_support_resources(journal_text, result["primary_emotion"], result["confidence"])
            st.session_state.needs_support = flagged

            if not flagged:
                from src.gemini_chat import generate_journal_response
                try:
                    new_rec = generate_journal_response(journal_text, result["primary_emotion"])
                except Exception:
                    new_rec = get_recommendation(result["primary_emotion"], result["confidence"], text=journal_text)
                rec_id = save_recommendation(user_id, result["primary_emotion"], new_rec)
                st.session_state.current_recommendation = new_rec
                st.session_state.current_recommendation_id = rec_id
                st.session_state.current_emotion_context = (result["primary_emotion"], result["confidence"])
                st.session_state.current_entry_text = journal_text
                st.session_state.feedback_given = False
            else:
                st.session_state.current_recommendation = None

            st.cache_data.clear()

    # ---- Wellness Recommendation / Support Section ----
    if st.session_state.get("needs_support"):
        st.subheader("💙 You Might Need Extra Support")
        st.warning(SUPPORT_RESOURCES_INDIA["message"])
        for res in SUPPORT_RESOURCES_INDIA["resources"]:
            st.write(f"**{res['name']}**: {res['contact']}")
        st.caption("If you're in immediate danger, please contact emergency services right away.")

    elif st.session_state.current_recommendation:
        st.subheader("💡 Wellness Suggestion")
        st.info(st.session_state.current_recommendation)

        col_a, col_b, col_c = st.columns([1, 1, 1])
        with col_a:
            if st.button("🔄 Give me another"):
                emotion, confidence = st.session_state.current_emotion_context
                entry_text = st.session_state.current_entry_text
                new_rec = get_recommendation(
                    emotion, confidence, text=entry_text,
                    exclude=st.session_state.current_recommendation
                )
                rec_id = save_recommendation(user_id, emotion, new_rec)
                st.session_state.current_recommendation = new_rec
                st.session_state.current_recommendation_id = rec_id
                st.session_state.feedback_given = False
                st.rerun()
        with col_b:
            if st.button("👍 Helpful", disabled=st.session_state.feedback_given):
                save_feedback(st.session_state.current_recommendation_id, was_helpful=True)
                st.session_state.feedback_given = True
                st.toast("Thanks for the feedback!")
        with col_c:
            if st.button("👎 Not helpful", disabled=st.session_state.feedback_given):
                save_feedback(st.session_state.current_recommendation_id, was_helpful=False)
                st.session_state.feedback_given = True
                st.toast("Got it, we'll keep tuning suggestions.")

        if st.session_state.feedback_given:
            st.caption("✅ Feedback recorded — thank you!")

    st.divider()
    st.subheader("🕓 Recent Entries")

    recent = get_recent_entries(user_id, limit=5)
    if not recent:
        st.info("No entries yet. Write your first journal entry above!")
    else:
        for entry in recent:
            emoji = EMOTION_EMOJI.get(entry["primary_emotion"], "")
            color = ENTRY_COLORS.get(entry["primary_emotion"], "#B0B0B0")
            entry_html = (
                f"<div style='border-left: 4px solid {color}; padding: 10px 14px; "
                f"border-radius: 6px; background-color: #FAFAFA; color: #111; margin-bottom: 8px;'>"
                f"<b>{entry['primary_emotion'].capitalize()}</b> {emoji} &nbsp;·&nbsp; "
                f"{entry['confidence']*100:.1f}% confidence &nbsp;·&nbsp; "
                f"🕐 {entry['created_at'][:16].replace('T', ' ')}"
                f"<br>{entry['entry_text']}</div>"
            )
            st.markdown(entry_html, unsafe_allow_html=True)

    # ---- CHAT SECTION (same tab, below journal) ----
    st.divider()
    st.subheader("💬 Or Talk it Out")
    st.caption("Prefer to chat instead? Type below — I'll respond based on how you're feeling.")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_message = st.chat_input("Type your message...")

    if user_message:
        st.session_state.chat_history.append({"role": "user", "content": user_message})
        with st.chat_message("user"):
            st.write(user_message)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = detector.detect(user_message)
                response = generate_chat_response(
                user_id, user_message, result, st.session_state.conversation_state,
                chat_history=st.session_state.chat_history
                )
                st.session_state.conversation_state = response["conversation_state"]

                entry_id = save_journal_entry(user_id, user_message, entry_type="chat")
                save_emotion_log(entry_id, result)

            if response["type"] == "support":
                st.warning(response["message"])
                for res in response["resources"]:
                    st.write(f"**{res['name']}**: {res['contact']}")
                bot_reply_text = response["message"]
            else:
                emoji = EMOTION_EMOJI.get(response["emotion"], "")
                st.write(f"{response['message']} {emoji}")
                bot_reply_text = response["message"]

        st.session_state.chat_history.append({"role": "assistant", "content": bot_reply_text})
        st.cache_data.clear()

# ============ TAB 2: DASHBOARD ============
with tab2:
    df = get_mood_dataframe(user_id)

    if df.empty:
        st.info("No data yet — write a few journal entries first to see your trends here.")
    else:
        stats = get_summary_stats(df)
        daily = get_daily_mood_trend(df)
        daily = get_rolling_average(daily, window=3)

        st.subheader("💡 Your Insights")
        insights = generate_insights(df, daily)
        for insight in insights:
            st.markdown(f"- {insight}")

        st.divider()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Entries", stats["total_entries"])
        col2.metric("Days Tracked", stats["days_tracked"])
        col3.metric("Most Common Mood", f"{EMOTION_EMOJI.get(stats['most_common_emotion'], '')} {stats['most_common_emotion'].capitalize()}")
        col4.metric("Overall Mood", get_mood_label(stats["avg_valence"]))

        st.divider()

        st.subheader("📈 How Your Mood Has Changed")
        st.caption("Each dot is a day. The blue line smooths out day-to-day noise so you can see the bigger trend.")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily["date"], y=daily["avg_valence"],
            mode="markers", name="Daily Mood",
            marker=dict(size=10, color="lightgray", line=dict(width=1, color="gray")),
            hovertemplate="%{x}<br>Mood Score: %{y:.1f}<extra></extra>"
        ))
        fig.add_trace(go.Scatter(
            x=daily["date"], y=daily["rolling_avg"],
            mode="lines", name="Trend",
            line=dict(color="#4A90D9", width=3)
        ))
        fig.update_layout(
            yaxis=dict(
                title="Mood",
                tickvals=[-3, -1.5, 0, 1.5, 3],
                ticktext=["😢 Struggling", "😔 Low", "😐 Neutral", "🙂 Good", "😊 Great"]
            ),
            xaxis_title="Date",
            hovermode="x unified",
            height=400,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("🎭 What You've Been Feeling")
            dist = get_emotion_distribution(df)
            dist["label"] = dist["emotion"].apply(lambda e: f"{EMOTION_EMOJI.get(e, '')} {e.capitalize()}")

            fig_pie = px.pie(
                dist, names="label", values="count",
                color="emotion", color_discrete_map=EMOTION_COLORS,
                hole=0.45
            )
            fig_pie.update_traces(textposition="outside", textinfo="label+percent")
            fig_pie.update_layout(height=380, showlegend=False)
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_right:
            st.subheader("📅 Your Weekly Pattern")
            dow = get_day_of_week_pattern(df)
            if not dow.empty:
                dow["mood_label"] = dow["avg_valence"].apply(get_mood_label)
                fig_bar = px.bar(
                    dow, x="day_of_week", y="avg_valence",
                    color="avg_valence", color_continuous_scale="RdYlGn",
                    range_color=[-3, 3],
                    hover_data={"mood_label": True, "avg_valence": False}
                )
                fig_bar.update_layout(
                    height=380,
                    yaxis=dict(
                        title="Mood",
                        tickvals=[-3, -1.5, 0, 1.5, 3],
                        ticktext=["😢", "😔", "😐", "🙂", "😊"]
                    ),
                    xaxis_title="",
                    coloraxis_showscale=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("Need more entries across different days to show this pattern.")