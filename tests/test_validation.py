from modules.validation import (
    validate_feedback,
    validate_feedback_batch,
    validate_search_keyword
)


def test_valid_feedback():
    valid, _ = validate_feedback("The delivery was excellent.")
    assert valid is True


def test_empty_feedback():
    valid, _ = validate_feedback("")
    assert valid is False


def test_whitespace_feedback():
    valid, _ = validate_feedback("   ")
    assert valid is False


def test_feedback_too_long():
    valid, _ = validate_feedback("a" * 5001)
    assert valid is False


def test_feedback_without_readable_text():
    valid, _ = validate_feedback("!@#$%^&*")
    assert valid is False


def test_valid_batch():
    valid, _ = validate_feedback_batch([
        "Good product",
        "Delivery was late"
    ])
    assert valid is True


def test_empty_batch():
    valid, _ = validate_feedback_batch([])
    assert valid is False


def test_batch_limit():
    valid, _ = validate_feedback_batch(
        ["Good product"] * 1001
    )
    assert valid is False


def test_valid_search_keyword():
    valid, _ = validate_search_keyword("delivery")
    assert valid is True


def test_short_search_keyword():
    valid, _ = validate_search_keyword("a")
    assert valid is False