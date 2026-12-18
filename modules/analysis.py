
from collections import Counter

from modules.sentiment import analyze_sentiment
from modules.aspect_extraction import extract_aspects


# ---------------------------------
# 1. EMOTION DETECTION
# ---------------------------------

EMOTION_KEYWORDS = {
    "Frustration": [
        "frustrated", "annoying", "annoyed",
        "angry", "ridiculous", "fed up",
        "terrible", "unacceptable",
        "late delivery", "never responded",
        "money deducted twice", "refund not received",
        "not arrived"
    ],

    "Disappointment": [
        "disappointed", "expected better",
        "poor experience", "not satisfied",
        "let down"
    ],

    "Confusion": [
        "confused", "unclear", "don't understand",
        "not sure", "difficult to understand"
    ],

    "Satisfaction": [
        "excellent", "amazing", "wonderful",
        "love it", "very happy", "satisfied",
        "great experience"
    ],

    "Urgent Concern": [
        "immediately", "urgent", "as soon as possible",
        "right now", "cannot wait"
    ]
}


# ---------------------------------
# 2. INTENT DETECTION
# ---------------------------------

INTENT_KEYWORDS = {
    "Complaint": [
        "problem", "issue", "bad", "poor",
        "terrible", "not working", "unhappy",
        "disappointed", "never responded",
        "late delivery", "deducted twice",
        "not arrived", "confusing"
    ],

    "Refund Request": [
        "refund", "money back",
        "return my money", "reimbursement"
    ],

    "Feature Request": [
        "please add", "would like",
        "need a feature", "should introduce",
        "it would be useful"
    ],

    "Suggestion": [
        "suggest", "recommend",
        "could improve", "should improve",
        "it would be better"
    ],

    "Appreciation": [
        "thank you", "excellent service",
        "great work", "well done",
        "love your product"
    ]
}


# ---------------------------------
# 3. URGENCY KEYWORDS
# ---------------------------------

URGENT_KEYWORDS = [
    "immediately",
    "urgent",
    "as soon as possible",
    "cannot access",
    "payment deducted twice",
    "charged twice",
    "account blocked",
    "data loss"
]


# ---------------------------------
# 4. ASPECT SENTIMENT RULES
# ---------------------------------

ASPECT_NEGATIVE_PATTERNS = {
    "Delivery": [
        "late", "delayed", "never arrived",
        "not delivered", "missing package"
    ],

    "Product Quality": [
        "damaged", "broken", "defective",
        "poor quality", "stopped working"
    ],

    "Pricing": [
        "overpriced", "too expensive",
        "hidden charges", "unexpected cost"
    ],

    "Payment": [
        "deducted twice", "charged twice",
        "payment failed", "incorrect charge",
        "money deducted", "wrong amount"
    ],

    "Refund": [
        "refund not received",
        "refund hasn't arrived",
        "refund has not arrived",
        "waiting for refund",
        "no refund",
        "refund is delayed",
        "refund not processed"
    ],

    "Customer Support": [
        "never responded", "no response",
        "ignored my complaint", "no reply",
        "did not respond"
    ],

    "User Experience": [
        "confusing", "difficult to use",
        "not user friendly", "not working",
        "crashes", "keeps crashing"
    ],

    "Packaging": [
        "damaged packaging", "poor packaging",
        "broken box"
    ]
}


ASPECT_POSITIVE_PATTERNS = {
    "Delivery": [
        "delivered on time", "fast delivery",
        "quick delivery", "prompt delivery"
    ],

    "Product Quality": [
        "excellent", "great quality",
        "durable", "well made"
    ],

    "Pricing": [
        "affordable", "reasonable price",
        "good value", "worth the price"
    ],

    "Payment": [
        "payment successful", "easy payment",
        "smooth transaction"
    ],

    "Refund": [
        "refund received", "quick refund",
        "refund processed successfully"
    ],

    "Customer Support": [
    "helpful",
    "polite",
    "support was excellent",
    "helpful support",
    "quick response",
    "resolved my issue",
    "excellent service",
    "responded quickly",
    "friendly support"
],

    "User Experience": [
        "easy to use", "user friendly",
        "smooth interface", "simple navigation"
    ],

    "Packaging": [
        "secure packaging", "well packaged",
        "excellent packaging"
    ]
}


# ---------------------------------
# 5. GENERAL LABEL DETECTION
# ---------------------------------

def detect_labels(text: str, keyword_map: dict) -> list:
    text_lower = text.lower()
    labels = []

    for label, keywords in keyword_map.items():
        if any(keyword in text_lower for keyword in keywords):
            labels.append(label)

    return labels


def detect_emotions(text: str) -> list:
    emotions = detect_labels(text, EMOTION_KEYWORDS)
    return emotions if emotions else ["Unspecified"]


def detect_intents(text: str) -> list:
    intents = detect_labels(text, INTENT_KEYWORDS)
    return intents if intents else ["General Feedback"]


# ---------------------------------
# 6. ASPECT-BASED SENTIMENT ANALYSIS
# ---------------------------------


import re


NEGATION_WORDS = {
    "not",
    "never",
    "no",
    "hardly",
    "isn't",
    "wasn't",
    "weren't",
    "doesn't",
    "didn't",
    "can't",
    "couldn't",
    "won't"
}


def phrase_is_negated(text, phrase):
    """
    Check whether a phrase is preceded by a negation word.
    """
    pattern = re.escape(phrase)

    match = re.search(
        r"(?<!\w)" + pattern + r"(?!\w)",
        text,
        flags=re.IGNORECASE
    )

    if not match:
        return False

    preceding_text = text[:match.start()].lower()

    preceding_words = re.findall(
        r"\b[\w']+\b",
        preceding_text
    )[-3:]

    return any(
        word in NEGATION_WORDS
        for word in preceding_words
    )


def analyze_aspect_sentiment(aspect: str, evidence: list) -> dict:
    """
    Analyze sentiment for one aspect.
    Handles basic negation and mixed sentiment.
    """

    text = " ".join(evidence).lower()

    negative_matches = []
    positive_matches = []

    negative_patterns = ASPECT_NEGATIVE_PATTERNS.get(
        aspect, []
    )

    positive_patterns = ASPECT_POSITIVE_PATTERNS.get(
        aspect, []
    )

    for phrase in negative_patterns:
        if phrase in text:
            if not phrase_is_negated(text, phrase):
                negative_matches.append(phrase)

    for phrase in positive_patterns:
        if phrase in text:
            if phrase_is_negated(text, phrase):
                negative_matches.append(
                    f"not {phrase}"
                )
            else:
                positive_matches.append(phrase)

    if negative_matches and positive_matches:
        label = "MIXED"

    elif negative_matches:
        label = "NEGATIVE"

    elif positive_matches:
        label = "POSITIVE"

    else:
        scores = [
            analyze_sentiment(sentence)
            for sentence in evidence
        ]

        labels = [
            score["label"]
            for score in scores
        ]

        if "POSITIVE" in labels and "NEGATIVE" in labels:
            label = "MIXED"

        elif "NEGATIVE" in labels:
            label = "NEGATIVE"

        elif "POSITIVE" in labels:
            label = "POSITIVE"

        else:
            label = "NEUTRAL"

    return {
        "label": label,
        "negative_evidence": negative_matches,
        "positive_evidence": positive_matches
    }


# ---------------------------------
# 7. OVERALL SENTIMENT
# ---------------------------------

def calculate_overall_sentiment(aspects: list, original_sentiment: dict) -> dict:
    """
    Combine aspect sentiments to determine overall sentiment.
    """

    labels = [
        item["sentiment"]
        for item in aspects
    ]

    if not labels:
        return original_sentiment

    has_positive = any(
        label in ["POSITIVE", "MIXED"]
        for label in labels
    )

    has_negative = any(
        label in ["NEGATIVE", "MIXED"]
        for label in labels
    )

    if has_positive and has_negative:
        label = "MIXED"

    elif has_negative:
        label = "NEGATIVE"

    elif has_positive:
        label = "POSITIVE"

    else:
        label = "NEUTRAL"

    result = original_sentiment.copy()
    result["label"] = label

    return result


# ---------------------------------
# 8. URGENCY CALCULATION
# ---------------------------------

def calculate_urgency(text: str, sentiment: dict) -> dict:

    text_lower = text.lower()
    score = 0

    for keyword in URGENT_KEYWORDS:
        if keyword in text_lower:
            score += 3

    if sentiment["label"] in ["NEGATIVE", "MIXED"]:
        score += 2

    if "Refund Request" in detect_intents(text):
        score += 1

    if score >= 5:
        priority = "CRITICAL"

    elif score >= 3:
        priority = "HIGH"

    elif score >= 1:
        priority = "MEDIUM"

    else:
        priority = "LOW"

    return {
        "score": min(score, 10),
        "priority": priority
    }


# ---------------------------------
# 9. COMPLETE FEEDBACK ANALYSIS
# ---------------------------------

def analyze_feedback(text: str) -> dict:
    """
    Complete customer feedback analysis.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Feedback cannot be empty.")

    sentiment = analyze_sentiment(text)

    aspects = extract_aspects(text)

    # Analyze each aspect separately
    for item in aspects:

        result = analyze_aspect_sentiment(
            item["aspect"],
            item["evidence"]
        )

        item["sentiment"] = result["label"]
        item["sentiment_evidence"] = result

    # Calculate overall sentiment
    sentiment = calculate_overall_sentiment(
        aspects,
        sentiment
    )

    emotions = detect_emotions(text)
    intents = detect_intents(text)

    urgency = calculate_urgency(
        text,
        sentiment
    )

    categories = [
        item["aspect"]
        for item in aspects
    ]

    return {
        "feedback": text,
        "overall_sentiment": sentiment,
        "aspects": aspects,
        "categories": categories,
        "emotions": emotions,
        "intents": intents,
        "urgency": urgency
    }


# ---------------------------------
# 10. BATCH ANALYSIS
# ---------------------------------

def analyze_batch(feedback_list: list) -> list:
    """Analyze multiple customer feedback records."""

    results = []

    for feedback in feedback_list:

        try:
            results.append(
                analyze_feedback(feedback)
            )

        except (ValueError, TypeError):
            results.append({
                "feedback": feedback,
                "error": "Invalid or empty feedback"
            })

    return results


# ---------------------------------
# 11. ANALYSIS SUMMARY
# ---------------------------------

def get_analysis_summary(results: list) -> dict:
    """Summarize a collection of analyzed feedback."""

    valid_results = [
        result
        for result in results
        if "error" not in result
    ]

    sentiment_counts = Counter(
        result["overall_sentiment"]["label"]
        for result in valid_results
    )

    category_counts = Counter(
        category
        for result in valid_results
        for category in result["categories"]
    )

    priority_counts = Counter(
        result["urgency"]["priority"]
        for result in valid_results
    )

    return {
        "total_feedback": len(results),
        "valid_feedback": len(valid_results),
        "sentiment_distribution": dict(sentiment_counts),
        "category_distribution": dict(category_counts),
        "priority_distribution": dict(priority_counts)
    }
