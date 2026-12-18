
from modules.analysis import analyze_feedback, analyze_batch


def test_empty_feedback():
    try:
        analyze_feedback("")
        assert False, "Empty feedback should be rejected"
    except ValueError:
        assert True


def test_multiple_aspects():
    text = (
        "The product quality is excellent, "
        "but delivery was late."
    )

    result = analyze_feedback(text)

    aspects = {
        item["aspect"]: item["sentiment"]
        for item in result["aspects"]
    }

    assert "Product Quality" in aspects
    assert "Delivery" in aspects


def test_refund_intent():
    result = analyze_feedback(
        "My refund has not arrived. I want my money back."
    )

    assert "Refund Request" in result["intents"]


def test_batch_analysis():
    reviews = [
        "Excellent product.",
        "Terrible delivery service."
    ]

    results = analyze_batch(reviews)

    assert len(results) == 2


if __name__ == "__main__":
    test_empty_feedback()
    test_multiple_aspects()
    test_refund_intent()
    test_batch_analysis()

    print("ALL ANALYSIS TESTS PASSED")

from modules.issue_clustering import cluster_issues


def test_delivery_clustering():
    reviews = [
        "My parcel arrived three days late.",
        "Delivery is taking too long.",
        "My order has not reached me on time."
    ]

    clusters = cluster_issues(reviews)

    assert len(clusters) == 1
    assert clusters[0]["count"] == 3
    assert clusters[0]["issue"] == "Delivery Issues"


def test_unrelated_feedback_clustering():
    reviews = [
        "My parcel arrived late.",
        "The mobile application keeps crashing.",
        "The product quality is excellent."
    ]

    clusters = cluster_issues(reviews)

    assert len(clusters) == 3


def test_single_feedback_similarity():
    reviews = [
        "The product quality is excellent."
    ]

    clusters = cluster_issues(reviews)

    assert clusters[0]["average_similarity"] is None
