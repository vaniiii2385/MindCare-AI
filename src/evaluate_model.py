import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
import matplotlib.pyplot as plt
import seaborn as sns
from src.emotion_detector import EmotionDetector

# ---------- Hand-curated test set ----------
# Each tuple: (text, true_label)
# Curated to match our model's exact 7 classes, with clear, unambiguous examples
TEST_SET = [
    ("I just got promoted at work, I'm thrilled!", "joy"),
    ("Best day of my life, everything went perfectly.", "joy"),
    ("I'm so happy right now, I can't stop smiling.", "joy"),
    ("We won the match, I'm overjoyed!", "joy"),
    ("I got into my dream college, I'm ecstatic.", "joy"),

    ("I lost my pet last week and I still feel empty.", "sadness"),
    ("Nothing feels the same since she left.", "sadness"),
    ("I feel so down today, like nothing matters.", "sadness"),
    ("I've been crying on and off all day.", "sadness"),
    ("I miss my old friends so much, it hurts.", "sadness"),

    ("I can't believe he lied to me again, I'm furious.", "anger"),
    ("This is so unfair, I'm absolutely livid.", "anger"),
    ("Stop interrupting me, it's driving me crazy!", "anger"),
    ("I'm sick of being ignored at meetings.", "anger"),
    ("How dare they cancel without telling me.", "anger"),

    ("I'm terrified of what the results will say.", "fear"),
    ("My hands are shaking just thinking about the interview.", "fear"),
    ("I can't sleep, I'm so scared something bad will happen.", "fear"),
    ("The thought of speaking on stage terrifies me.", "fear"),
    ("I'm panicking about the exam tomorrow.", "fear"),

    ("That smell from the garbage is disgusting.", "disgust"),
    ("I can't believe he ate that, it's revolting.", "disgust"),
    ("The state of that bathroom made me feel sick.", "disgust"),
    ("Ugh, that video was so gross I had to look away.", "disgust"),
    ("The food was spoiled and smelled awful.", "disgust"),

    ("Wait, you're moving to another country? I did not see that coming!", "surprise"),
    ("I can't believe you remembered my birthday, wow!", "surprise"),
    ("She showed up unannounced, I was shocked.", "surprise"),
    ("What? He got the job? That's unexpected.", "surprise"),
    ("I never expected to see you here!", "surprise"),

    ("I went to the store and bought some groceries.", "neutral"),
    ("The meeting is scheduled for 3pm tomorrow.", "neutral"),
    ("I finished my homework and watched TV.", "neutral"),
    ("The weather today is cloudy with a chance of rain.", "neutral"),
    ("I need to submit the report by Friday.", "neutral"),
]


def run_evaluation():
    detector = EmotionDetector()

    texts = [t[0] for t in TEST_SET]
    true_labels = [t[1] for t in TEST_SET]
    predicted_labels = []

    print("Running predictions on test set...\n")
    for text, true_label in zip(texts, true_labels):
        result = detector.detect(text)
        pred = result["primary_emotion"]
        predicted_labels.append(pred)
        status = "✅" if pred == true_label else "❌"
        print(f"{status} True: {true_label:10s} | Predicted: {pred:10s} | \"{text}\"")

    # ---- Metrics ----
    acc = accuracy_score(true_labels, predicted_labels)
    f1 = f1_score(true_labels, predicted_labels, average="weighted")

    print(f"\n{'='*50}")
    print(f"Accuracy:        {acc*100:.2f}%")
    print(f"Weighted F1:     {f1:.4f}")
    print(f"{'='*50}\n")

    print("Classification Report:\n")
    print(classification_report(true_labels, predicted_labels, zero_division=0))

    # ---- Confusion Matrix ----
    labels = sorted(set(true_labels) | set(predicted_labels))
    cm = confusion_matrix(true_labels, predicted_labels, labels=labels)

    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels)
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.title("Emotion Classifier — Confusion Matrix")
    plt.tight_layout()
    plt.savefig("confusion_matrix.png", dpi=150)
    print("Confusion matrix saved as confusion_matrix.png")
    plt.show()


if __name__ == "__main__":
    run_evaluation()