
from database.db import (
    initialize_database,
    save_feedback,
    get_all_feedback,
    get_feedback_count,
    get_feedback_by_id,
    search_feedback
)


def test_database_initialization():
    initialize_database()


def test_save_and_retrieve_feedback():
    initialize_database()

    test_record = {
        "customer_id": "TEST_MEMORY_001",
        "feedback": "My delivery was late.",
        "overall_sentiment": "NEGATIVE",
        "priority": "HIGH",
        "aspects": ["Delivery"]
    }

    record_id = save_feedback(test_record)

    saved_record = get_feedback_by_id(record_id)

    assert saved_record is not None
    assert saved_record["feedback_text"] == "My delivery was late."
    assert saved_record["sentiment"] == "NEGATIVE"
    assert saved_record["aspects"] == ["Delivery"]


def test_feedback_count():
    initialize_database()

    before = get_feedback_count()

    save_feedback({
        "customer_id": "TEST_MEMORY_002",
        "feedback": "Payment failed.",
        "overall_sentiment": "NEGATIVE",
        "priority": "HIGH",
        "aspects": ["Payment"]
    })

    assert get_feedback_count() == before + 1


def test_search_feedback():
    initialize_database()

    save_feedback({
        "customer_id": "TEST_MEMORY_003",
        "feedback": "Refund has not arrived.",
        "overall_sentiment": "NEGATIVE",
        "priority": "HIGH",
        "aspects": ["Refund"]
    })

    results = search_feedback("Refund")

    assert len(results) >= 1
    assert any("Refund" in item["feedback_text"] for item in results)


def test_retrieval_persists():
    initialize_database()

    save_feedback({
        "customer_id": "TEST_MEMORY_004",
        "feedback": "The app is crashing.",
        "overall_sentiment": "NEGATIVE",
        "priority": "MEDIUM",
        "aspects": ["User Experience"]
    })

    # Open a fresh database connection through the retrieval function.
    records = get_all_feedback()

    assert any(
        item["customer_id"] == "TEST_MEMORY_004"
        for item in records
    )
