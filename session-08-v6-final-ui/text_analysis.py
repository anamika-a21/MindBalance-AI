
import re
from collections import Counter

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "because", "but", "by",
    "for", "from", "has", "have", "i", "in", "is", "it", "my", "of",
    "on", "or", "that", "the", "to", "was", "were", "with", "you", "your",
}


def analyze_text(text: str) -> dict:
    words = re.findall(r"[A-Za-z']+", text.lower())
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    useful = [w for w in words if w not in STOP_WORDS and len(w) > 2]
    return {
        "word_count": len(words),
        "unique_words": len(set(words)),
        "sentence_count": len(sentences),
        "reading_time_minutes": max(0.1, round(len(words) / 200, 1)),
        "top_keywords": Counter(useful).most_common(10),
    }
