import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Run once to download required NLTK data
def download_nltk_resources():
    resources = ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]
    for r in resources:
        try:
            nltk.data.find(f"tokenizers/{r}" if "punkt" in r else f"corpora/{r}")
        except LookupError:
            nltk.download(r)

download_nltk_resources()

stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


def light_clean(text: str) -> str:
    """
    Minimal cleaning — safe to feed into the transformer model.
    Keeps sentence structure intact (important for context-aware emotion detection).
    """
    text = text.strip()
    text = re.sub(r"http\S+|www\S+", "", text)   # remove URLs
    text = re.sub(r"\s+", " ", text)              # collapse whitespace
    return text


def deep_clean_tokens(text: str) -> list[str]:
    """
    Full NLP preprocessing — used for analytics, keyword extraction,
    word clouds, etc. NOT used as input to the transformer.
    """
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    tokens = word_tokenize(text)
    tokens = [t for t in tokens if t not in stop_words and len(t) > 2]
    tokens = [lemmatizer.lemmatize(t) for t in tokens]
    return tokens


if __name__ == "__main__":
    sample = "I've been feeling really anxious about my exams lately, can't sleep well :("
    print("Light cleaned:", light_clean(sample))
    print("Deep cleaned tokens:", deep_clean_tokens(sample))