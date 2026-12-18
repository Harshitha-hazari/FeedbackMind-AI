
from collections import Counter

from database.db import (
    initialize_database,
    save_feedback,
    get_all_feedback,
    get_feedback_count
)

from modules.analysis import (
    analyze_batch,
    get_analysis_summary
)


def get_historical_category_counts(records):
    """Count issue categories from previously stored feedback."""

    counts = Counter()

    for record in records:
        aspects = record.get("aspects", [])

        for aspect in aspects:
            if isinstance(aspect, dict):
                category = aspect.get("aspect")
                if category:
                    counts[category] += 1
            elif isinstance(aspect, str):
                counts[aspect] += 1

    return dict(counts)


def get_current_category_counts(results):
    """Count issue categories in the newly analysed batch."""

    counts = Counter()

    for result in results:
        if "error" in result:
            continue

        for category in result.get("categories", []):
            counts[category] += 1

    return dict(counts)


def compare_category_counts(old_counts, new_counts):
    """Compare category counts between historical and new feedback."""

    all_categories = sorted(set(old_counts) | set(new_counts))

    comparison = []

    for category in all_categories:
        old_count = old_counts.get(category, 0)
        new_count = new_counts.get(category, 0)

        comparison.append({
            "category": category,
            "historical_count": old_count,
            "new_batch_count": new_count,
            "change": new_count - old_count
        })

    comparison.sort(
        key=lambda item: item["new_batch_count"],
        reverse=True
    )

    return comparison


def process_feedback_batch(feedback_list, customer_ids=None):
    """
    Analyse a new batch, save valid results,
    and compare it with previously stored feedback.
    """

    if not isinstance(feedback_list, list):
        raise TypeError("feedback_list must be a list.")

    if not feedback_list:
        raise ValueError("Please provide at least one feedback entry.")

    if customer_ids is not None:
        if len(customer_ids) != len(feedback_list):
            raise ValueError(
                "customer_ids and feedback_list must have equal lengths."
            )

    initialize_database()

    # Read historical records BEFORE saving the new batch.
    historical_records = get_all_feedback()
    historical_count = len(historical_records)

    historical_categories = get_historical_category_counts(
        historical_records
    )

    # Analyse the new feedback.
    results = analyze_batch(feedback_list)

    # Save only valid analysis results.
    saved_ids = []

    for index, result in enumerate(results):
        if "error" in result:
            continue

        customer_id = None

        if customer_ids is not None:
            customer_id = customer_ids[index]

        result["customer_id"] = customer_id

        feedback_id = save_feedback(result)
        saved_ids.append(feedback_id)

    # Calculate new batch statistics.
    summary = get_analysis_summary(results)

    new_categories = get_current_category_counts(results)

    # Compare new feedback with previously stored feedback.
    category_comparison = compare_category_counts(
        historical_categories,
        new_categories
    )

    return {
        "analysis_results": results,
        "summary": summary,
        "historical_feedback_count": historical_count,
        "new_feedback_saved": len(saved_ids),
        "total_feedback_in_memory": get_feedback_count(),
        "saved_feedback_ids": saved_ids,
        "historical_category_counts": historical_categories,
        "new_category_counts": new_categories,
        "category_comparison": category_comparison
    }


def retrieve_memory():
    """Retrieve all previously saved feedback."""

    initialize_database()
    return get_all_feedback()


def search_memory(keyword):
    """Search previously saved feedback by text."""

    from database.db import search_feedback

    initialize_database()
    return search_feedback(keyword)
