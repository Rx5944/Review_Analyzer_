import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

# Ensure VADER lexicon is available (safe for deployment)
def ensure_nltk_data():
    try:
        nltk.data.find('sentiment/vader_lexicon')
    except LookupError:
        nltk.download('vader_lexicon')

# Initialize once
ensure_nltk_data()
sia = SentimentIntensityAnalyzer()


def analyze_review_text(text: str) -> dict:
    """Analyze a single review using VADER sentiment analysis."""
    if not text or not text.strip():
        return {
            "sentiment": "neutral",
            "reason": "No text was provided."
        }

    scores = sia.polarity_scores(text.strip())
    compound = scores['compound']

    if compound >= 0.05:
        sentiment = "positive"
    elif compound <= -0.05:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    reason = f"Classified as {sentiment} (compound score: {compound:.2f}) using VADER."

    return {
        "sentiment": sentiment,
        "reason": reason,
        "score": compound
    }


def analyze_reviews_bulk(reviews: list) -> list:
    """Analyze multiple reviews and return structured results."""
    results = []

    for review in reviews:
        if review and review.strip():
            result = analyze_review_text(review)
            results.append({
                "text": review,
                "sentiment": result["sentiment"],
                "score": result["score"],
                "reason": result["reason"]
            })

    return results


def summarize_reviews(sentiments: list) -> str:
    """Generate summary from a list of sentiment labels."""
    if not sentiments:
        return "No reviews available to summarize."

    positive = sentiments.count('positive')
    negative = sentiments.count('negative')
    neutral = sentiments.count('neutral')
    total = len(sentiments)

    return (
        f"Out of {total} reviews: "
        f"{positive} positive, "
        f"{negative} negative, "
        f"{neutral} neutral."
    )
