
from modules.analysis import analyze_feedback


def get_aspect(result, aspect_name):
    return next(
        (
            item for item in result["aspects"]
            if item["aspect"] == aspect_name
        ),
        None
    )


def test_positive_product_quality():
    result = analyze_feedback(
        "The product quality is excellent."
    )

    aspect = get_aspect(result, "Product Quality")

    assert aspect is not None
    assert aspect["sentiment"] == "POSITIVE"


def test_negative_delivery():
    result = analyze_feedback(
        "The delivery was late."
    )

    aspect = get_aspect(result, "Delivery")

    assert aspect is not None
    assert aspect["sentiment"] == "NEGATIVE"


def test_mixed_feedback():
    result = analyze_feedback(
        "The product quality is excellent, "
        "but delivery was late."
    )

    product = get_aspect(result, "Product Quality")
    delivery = get_aspect(result, "Delivery")

    assert product["sentiment"] == "POSITIVE"
    assert delivery["sentiment"] == "NEGATIVE"
    assert result["overall_sentiment"]["label"] == "MIXED"


def test_negative_refund():
    result = analyze_feedback(
        "My refund has not arrived."
    )

    aspect = get_aspect(result, "Refund")

    assert aspect is not None
    assert aspect["sentiment"] == "NEGATIVE"


def test_positive_and_negative_support():
    result = analyze_feedback(
        "Customer support was helpful, "
        "but customer support never responded to my second complaint."
    )

    aspect = get_aspect(result, "Customer Support")

    assert aspect is not None
    assert aspect["sentiment"] == "MIXED"


def test_empty_feedback():
    try:
        analyze_feedback("")
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_multiple_categories():
    result = analyze_feedback(
        "The payment was deducted twice "
        "and my refund has not arrived."
    )

    assert "Payment" in result["categories"]
    assert "Refund" in result["categories"]
