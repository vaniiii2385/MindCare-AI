import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def generate_chat_reply(user_message: str, emotion: str, chat_history: list) -> str:
    """
    Generates a natural, empathetic chatbot reply using Gemini.
    chat_history: list of {"role": "user"/"assistant", "content": str}
    """
    history_text = ""
    for msg in chat_history[-6:]:  # keep last few turns for context, avoid huge prompts
        speaker = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{speaker}: {msg['content']}\n"

    prompt = f"""You are a warm, supportive wellness companion chatbot (not a licensed therapist).
Speak naturally and conversationally, like a caring friend who listens well.
Never diagnose. Never tell the user exactly what decision to make — instead, help them
think clearly by reflecting on what they said and asking thoughtful questions when useful.
Keep replies short (2-4 sentences), natural, and specific to what the user actually said.

Conversation so far:
{history_text}

The user's latest message: "{user_message}"
Detected emotion: {emotion}

Reply as the assistant:"""

    response = client.models.generate_content(
      model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip()

def generate_journal_response(entry_text: str, emotion: str) -> str:
    """
    Generates a warm, specific reflection + suggestion for a journal entry
    (no conversation history needed, since journal entries are standalone).
    """
    prompt = f"""You are a warm, supportive wellness companion (not a licensed therapist).
Someone just wrote this journal entry: "{entry_text}"
Their detected emotion is: {emotion}.

Write a short, warm response (2-3 sentences) that:
1. Acknowledges specifically what they wrote (not generically)
2. Validates the feeling without being preachy
3. Offers one gentle, concrete thought or suggestion — never tell them exactly what to decide

Reply directly, no preamble:"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )
    return response.text.strip()