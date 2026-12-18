
from collections import Counter

from database.db import (
    get_all_feedback,
    get_feedback_count,
    search_feedback
)

from modules.issue_clustering import cluster_issues
from modules.trend_analysis import (
    compare_weekly_periods,
    get_category_trends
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
        record for record in records
        if record.get("priority") in ["HIGH", "CRITICAL"]
    ]


def get_feedback_by_category(category):
    if not category:
        return []

    records = get_all_feedback()
    matching_records = []

    category_lower = category.lower()

    for record in records:
        aspects = record.get("aspects", [])

        for aspect in aspects:

            if isinstance(aspect, dict):
                aspect_name = (
                    aspect.get("category")
                    or aspect.get("aspect")
                    or aspect.get("name")
                    or ""
                )
            else:
                aspect_name = str(aspect)

            if aspect_name.lower() == category_lower:
                matching_records.append(record)
                break

    return matching_records


def get_recent_feedback(limit=5):
    records = get_all_feedback()

    return records[:max(1, min(int(limit), 20))]


def get_trend_report():
    records = get_all_feedback()

    return {
        "weekly_comparison": compare_weekly_periods(records),
        "category_trends": get_category_trends(records)
    }


def get_available_tools():
    return [
        "get_memory_summary",
        "search_feedback_tool",
        "cluster_stored_feedback",
        "get_urgent_feedback",
        "get_feedback_by_category",
        "get_recent_feedback",
        "get_trend_report"
    ]
