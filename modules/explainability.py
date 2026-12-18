
def explain_feedback(result: dict) -> dict:
    """
    Generate a transparent explanation from existing
    FeedbackMind AI analysis results.
    """

    if not isinstance(result, dict):
        raise ValueError("Analysis result must be a dictionary.")

    feedback = result.get("feedback", "")

    if not feedback:
        raise ValueError("Feedback text is missing.")

    sentiment_data = result.get("overall_sentiment", {})
    sentiment = sentiment_data.get("label", "UNKNOWN")

    aspects = result.get("aspects", [])
    emotions = result.get("emotions", [])
    intents = result.get("intents", [])
    urgency = result.get("urgency", {})

    aspect_explanations = []

    for aspect in aspects:

        evidence_data = aspect.get("sentiment_evidence", {})

        positive_evidence = evidence_data.get(
            "positive_evidence", []
        )

        negative_evidence = evidence_data.get(
            "negative_evidence", []
        )

        aspect_explanations.append({
            "aspect": aspect.get("aspect", "Unknown"),
            "sentiment": aspect.get("sentiment", "UNKNOWN"),
            "positive_evidence": positive_evidence,
            "negative_evidence": negative_evidence
        })

    explanation_parts = []

    explanation_parts.append(
        f"Overall sentiment was classified as {sentiment}."
    )

    for item in aspect_explanations:

        explanation_parts.append(
            f"{item['aspect']}: {item['sentiment']}."
        )

        if item["positive_evidence"]:
            explanation_parts.append(
                "Positive evidence: "
                + ", ".join(item["positive_evidence"])
                + "."
            )

        if item["negative_evidence"]:
            explanation_parts.append(
                "Negative evidence: "
                + ", ".join(item["negative_evidence"])
                + "."
            )

    if emotions:
        explanation_parts.append(
            "Detected emotions: " + ", ".join(emotions) + "."
        )

    if intents:
        explanation_parts.append(
            "Detected intents: " + ", ".join(intents) + "."
        )

    priority = urgency.get("priority", "UNKNOWN")
    score = urgency.get("score", 0)

    explanation_parts.append(
        f"Urgency priority: {priority} (score: {score})."
    )

    return {
        "feedback": feedback,
        "overall_sentiment": sentiment,
        "aspect_explanations": aspect_explanations,
        "emotions": emotions,
        "intents": intents,
        "urgency": urgency,
        "explanation": " ".join(explanation_parts)
    }
