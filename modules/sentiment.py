
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text: str) -> dict:
    """
    Analyze the sentiment of a customer feedback message.
    Returns sentiment label and VADER scores.
    """

    if not isinstance(text, str) or not text.strip():
        return {
            "label": "NEUTRAL",
            "positive": 0.0,
            "negative": 0.0,
            "neutral": 1.0,
            "compound": 0.0
        }

    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        label = "POSITIVE"
    elif compound <= -0.05:
        label = "NEGATIVE"
    else:
        label = "NEUTRAL"

    return {
        "label": label,
        "positive": round(scores["pos"], 4),
        "negative": round(scores["neg"], 4),
        "neutral": round(scores["neu"], 4),
        "compound": round(compound, 4)
    }
