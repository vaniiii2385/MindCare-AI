from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch


class ResponseGenerator:
    def is_valid_response(self, text: str, entry_text: str) -> bool:
        """
        Basic quality gate — catches the most common failure modes of
        small generative models: too short, empty, or just echoing the prompt.
        """
        if not text or len(text.strip()) < 15:
            return False

        # Reject if it just parrots back the entry text almost verbatim
        if entry_text.lower().strip() in text.lower():
            return False

        # Reject if it looks like leftover prompt/instruction text
        red_flags = ["journal entry", "detected emotion", "write a short", "acknowledges what they"]
        if any(flag in text.lower() for flag in red_flags):
            return False

        return True
    def __init__(self):
        model_name = "google/flan-t5-small"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    def generate(self, entry_text: str, emotion: str, context: str) -> str:
        prompt = self._build_prompt(entry_text, emotion, context)

        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=80,
            do_sample=True,
            temperature=0.8,
            top_p=0.9,
        )

        text = self.tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
        return self._clean(text)

    def _build_prompt(self, entry_text: str, emotion: str, context: str) -> str:
        return (
            f"A person wrote this journal entry: \"{entry_text}\"\n"
            f"Their detected emotion is: {emotion}.\n"
            f"The topic seems related to: {context}.\n\n"
            "Write a short, warm, specific response (2-3 sentences) that directly "
            "acknowledges what they wrote, validates how they feel without being "
            "dismissive, and offers one concrete, encouraging next step. "
            "Do not be preachy or generic. Do not repeat generic phrases like "
            "'it's okay to feel this way'. Be specific to what they actually said."
        )

    def _clean(self, text: str) -> str:
        text = text.replace("Response:", "").strip()
        return text


if __name__ == "__main__":
    gen = ResponseGenerator()

    test_cases = [
        ("I don't think I'll be able to crack my placement.", "sadness", "career_exam"),
        ("I had a huge fight with my best friend today.", "anger", "relationships"),
        ("I've barely slept in 3 days because of deadlines.", "fear", "work_stress"),
    ]

    for text, emotion, context in test_cases:
        print(f"\nEntry: {text}")
        response = gen.generate(text, emotion, context)
        print(f"→ Generated: {response}")