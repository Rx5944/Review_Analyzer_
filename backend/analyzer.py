import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

# Download VADER lexicon if not already
nltk.download('vader_lexicon', quiet=True)

# Initialize the analyzer
sia = SentimentIntensityAnalyzer()


def analyze_review_text(text: str) -> dict:
    """Use NLTK VADER to classify sentiment."""
    if not text or not text.strip():
        return {"sentiment": "neutral", "reason": "No text was provided."}

    scores = sia.polarity_scores(text.strip())
    compound = scores['compound']

    if compound >= 0.05:
        sentiment = "positive"
    elif compound <= -0.05:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    reason = f"Sentiment classified with compound score {compound:.2f} using VADER."

    return {"sentiment": sentiment, "reason": reason}


def summarize_reviews(reviews: list) -> str:
    """Provide a simple summary based on sentiment counts."""
    if not reviews:
        return "No reviews available to summarize."

    sentiments = []
    for review in reviews:
        if review.strip():
            result = analyze_review_text(review)
            sentiments.append(result['sentiment'])

    positive = sentiments.count('positive')
    negative = sentiments.count('negative')
    neutral = sentiments.count('neutral')
    total = len(sentiments)

    if total == 0:
        return "No valid reviews to summarize."

    summary = f"Out of {total} reviews: {positive} positive, {negative} negative, {neutral} neutral."
    return summary
