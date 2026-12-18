
from collections import Counter

from database.db import (
    get_all_feedback,
    get_feedback_count,
    search_feedback
)

from modules.issue_clustering import cluster_issues
from modules.trend_analysis import (
    get_category_trends,
    compare_weekly_periods
)


def get_memory_summary():
    records = get_all_feedback()

    sentiments = Counter(
        record["sentiment"]
        for record in records
        if record.get("sentiment")
    )

    priorities = Counter(
        record["priority"]
        for record in records
        if record.get("priority")
    )

    return {
        "total_feedback": get_feedback_count(),
        "sentiment_distribution": dict(sentiments),
        "priority_distribution": dict(priorities)
    }


def search_feedback_tool(keyword):
    if not keyword or not keyword.strip():
        return []

    return search_feedback(keyword.strip())


def cluster_stored_feedback():
    records = get_all_feedback()

    feedback_texts = [
        record["feedback_text"]
        for record in records
        if record.get("feedback_text")
    ]

    if not feedback_texts:
        return []

    return cluster_issues(feedback_texts)


def get_urgent_feedback():
    records = get_all_feedback()

    return [
        record
        for record in records
        if record.get("priority") in ["HIGH", "CRITICAL"]
    ]


def get_trend_report():
    """
    Retrieve historical trend results and supporting feedback.
    """

    records = get_all_feedback()

    if not records:
        return {
            "status": "no_data",
            "message": "No feedback records are stored.",
            "comparison": [],
            "evidence": []
        }

    weekly_result = compare_weekly_periods(records)
    category_result = get_category_trends(records)

    evidence = []

    if weekly_result["status"] == "success":
        increasing_categories = [
            item["category"]
            for item in weekly_result["comparison"]
            if item["status"] == "INCREASING"
        ]

        for category in increasing_categories:
            matching_records = search_feedback(category)

            for record in matching_records[:3]:
                evidence.append({
                    "category": category,
                    "feedback_id": record["id"],
                    "feedback": record["feedback_text"],
                    "sentiment": record["sentiment"],
                    "priority": record["priority"]
                })

    return {
        "status": weekly_result["status"],
        "weekly_comparison": weekly_result,
        "category_distribution": (
            category_result.to_dict(orient="records")
            if not category_result.empty
            else []
        ),
        "evidence": evidence
    }


def get_available_tools():
    return [
        "get_memory_summary",
        "search_feedback_tool",
        "cluster_stored_feedback",
        "get_urgent_feedback",
        "get_trend_report"
    ]
