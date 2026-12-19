
from collections import Counter, defaultdict

from modules.visual_memory import get_visual_memory_summary
from database.visual_db import get_all_visual_cases


def analyze_recurring_visual_issues():

    cases = get_all_visual_cases()

    if not cases:
        return {
            "total_cases": 0,
            "recurring_products": [],
            "issue_frequency": {},
            "insights": []
        }

    product_counter = Counter()
    issue_counter = Counter()

    for case in cases:

        product = case.get(
            "product_name", "Unknown"
        )

        product_counter[product] += 1

        findings = str(
            case.get("visual_analysis", "")
        ).lower()

        complaint = str(
            case.get("complaint", "")
        ).lower()

        combined_text = findings + " " + complaint

        keywords = [
            "damage",
            "broken",
            "crack",
            "defect",
            "scratch",
            "missing",
            "leak",
            "discoloration"
        ]

        for keyword in keywords:

            if keyword in combined_text:
                issue_counter[keyword] += 1

    recurring_products = [
        {
            "product": product,
            "cases": count
        }
        for product, count in product_counter.items()
        if count > 1
    ]

    insights = []

    for issue, count in issue_counter.items():

        if count > 1:
            insights.append(
                f"Repeated mentions of '{issue}' "
                f"found in {count} cases."
            )

    return {
        "total_cases": len(cases),
        "recurring_products": recurring_products,
        "issue_frequency": dict(issue_counter),
        "insights": insights
    }


def generate_decision_recommendations():

    analysis = analyze_recurring_visual_issues()

    recommendations = []

    if analysis["total_cases"] == 0:
        return [
            "Collect more visual complaint cases before generating recommendations."
        ]

    for product in analysis["recurring_products"]:

        recommendations.append(
            f"Review quality-control records for "
            f"{product['product']} because it has "
            f"{product['cases']} saved visual cases."
        )

    for issue, count in analysis["issue_frequency"].items():

        if count >= 3:

            recommendations.append(
                f"Investigate the repeated '{issue}' "
                f"complaint pattern ({count} mentions)."
            )

    if not recommendations:
        recommendations.append(
            "Continue monitoring visual complaints "
            "to identify reliable recurring patterns."
        )

    return recommendations
