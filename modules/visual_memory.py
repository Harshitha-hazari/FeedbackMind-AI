
from database.visual_db import (
    get_all_visual_cases,
    get_visual_case_count
)


def get_visual_memory_summary():
    """Return basic statistics about saved visual cases."""

    cases = get_all_visual_cases()

    if not cases:
        return {
            "total_cases": 0,
            "products": [],
            "recent_cases": []
        }

    products = sorted({
        case["product_name"]
        for case in cases
    })

    recent_cases = sorted(
        cases,
        key=lambda case: case["created_at"],
        reverse=True
    )[:5]

    return {
        "total_cases": get_visual_case_count(),
        "products": products,
        "recent_cases": recent_cases
    }


def search_visual_memory(query, limit=5):
    """
    Find historical cases using simple keyword matching.
    """

    if not query or not query.strip():
        return []

    cases = get_all_visual_cases()

    query_words = set(query.lower().split())

    matches = []

    for case in cases:

        searchable_text = (
            str(case.get("product_name", "")) + " " +
            str(case.get("complaint", "")) + " " +
            str(case.get("visual_analysis", ""))
        ).lower()

        score = sum(
            1 for word in query_words
            if len(word) > 2 and word in searchable_text
        )

        if score > 0:
            matches.append((score, case))

    matches.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        case for score, case in matches[:limit]
    ]
