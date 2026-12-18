
from modules.trend_analysis import (
    get_daily_trends,
    get_category_trends,
    compare_weekly_periods
)


def create_test_records():
    records = []

    # Previous week: 6 records
    for i in range(6):
        records.append({
            "id": i + 1,
            "created_at": f"2026-12-04 10:00:0{i}",
            "sentiment": "NEGATIVE",
            "priority": "HIGH",
            "aspects": [
                {"category": "Delivery"}
            ]
        })

    # Current week: 6 records
    for i in range(6):
        records.append({
            "id": i + 7,
            "created_at": f"2026-12-11 10:00:0{i}",
            "sentiment": "NEGATIVE",
            "priority": "HIGH",
            "aspects": [
                {"category": "Delivery"},
                {"category": "Refund"}
            ]
        })

    return records


def test_daily_trends():
    records = create_test_records()
    result = get_daily_trends(records)

    assert not result.empty
    assert "total_feedback" in result.columns


def test_category_trends():
    records = create_test_records()
    result = get_category_trends(records)

    assert not result.empty
    assert "Delivery" in result["category"].values
    assert "Refund" in result["category"].values


def test_weekly_comparison():
    records = create_test_records()
    result = compare_weekly_periods(records)

    assert result["status"] == "success"

    refund = next(
        item for item in result["comparison"]
        if item["category"] == "Refund"
    )

    assert refund["status"] == "INCREASING"
