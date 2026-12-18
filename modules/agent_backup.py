
from modules.tools import (
    get_memory_summary,
    search_feedback_tool,
    cluster_stored_feedback,
    get_urgent_feedback,
    get_trend_report,
    get_available_tools
)


def format_trend_answer(result):
    if result["status"] == "no_data":
        return result["message"]

    if result["status"] != "success":
        weekly = result["weekly_comparison"]

        return (
            "I do not have enough historical feedback to compare "
            "the latest 7-day period with the previous 7-day period.\n"
            f"Latest period records: "
            f"{weekly.get('current_feedback', 0)}\n"
            f"Previous period records: "
            f"{weekly.get('previous_feedback', 0)}"
        )

    weekly = result["weekly_comparison"]

    lines = [
        "Historical trend analysis:",
        f"Previous period: {weekly['previous_period']}",
        f"Latest period: {weekly['current_period']}",
        f"Previous feedback records: {weekly['previous_feedback']}",
        f"Latest feedback records: {weekly['current_feedback']}",
        "",
        "Category changes (percentage points):"
    ]

    for item in weekly["comparison"]:
        lines.append(
            f"- {item['category']}: "
            f"{item['previous_percentage']}% -> "
            f"{item['current_percentage']}% "
            f"({item['change_percentage_points']:+.2f} points, "
            f"{item['status']})"
        )

    if result["evidence"]:
        lines.extend([
            "",
            "Supporting feedback records:"
        ])

        for record in result["evidence"][:8]:
            lines.append(
                f"- [{record['category']}] "
                f"Record #{record['feedback_id']}: "
                f"{record['feedback']}"
            )
    else:
        lines.extend([
            "",
            "No matching feedback text was retrieved for "
            "the increasing categories."
        ])

    lines.extend([
        "",
        "Note: These results show changes in category share, "
        "not proof of the cause of those changes."
    ])

    return "\n".join(lines)


def run_agent(question):
    if not isinstance(question, str) or not question.strip():
        return {
            "answer": "Please enter a question.",
            "tool_used": None,
            "evidence": []
        }

    query = question.lower().strip()

    # 1. Historical trend questions
    trend_keywords = [
        "trend",
        "increasing",
        "decreasing",
        "growing",
        "growth",
        "over time",
        "last week",
        "previous week",
        "weekly",
        "historical",
        "getting worse",
        "changing"
    ]

    if any(word in query for word in trend_keywords):
        result = get_trend_report()

        return {
            "answer": format_trend_answer(result),
            "tool_used": "get_trend_report",
            "evidence": result
        }

    # 2. Recurring issue questions
    cluster_keywords = [
        "recurring",
        "repeated",
        "common issues",
        "similar complaints",
        "clusters",
        "cluster",
        "patterns"
    ]

    if any(word in query for word in cluster_keywords):
        result = cluster_stored_feedback()

        if not result:
            answer = "No feedback clusters are available yet."
        else:
            lines = ["Recurring issue clusters:"]

            for cluster in result:
                lines.append(
                    f"- {cluster.get('category', 'Unclassified')}: "
                    f"{cluster.get('count', 0)} feedback records"
                )

            answer = "\n".join(lines)

        return {
            "answer": answer,
            "tool_used": "cluster_stored_feedback",
            "evidence": result
        }

    # 3. Urgent complaint questions
    urgent_keywords = [
        "urgent",
        "critical",
        "high priority",
        "serious complaints",
        "important complaints"
    ]

    if any(word in query for word in urgent_keywords):
        result = get_urgent_feedback()

        answer = (
            f"Found {len(result)} high or critical priority "
            "feedback records."
        )

        return {
            "answer": answer,
            "tool_used": "get_urgent_feedback",
            "evidence": result
        }

    # 4. Search questions
    search_keywords = [
        "find",
        "search",
        "show",
        "complaints about",
        "feedback about",
        "feedback on"
    ]

    if any(word in query for word in search_keywords):
        search_terms = [
            "delivery",
            "refund",
            "payment",
            "product",
            "quality",
            "support",
            "website",
            "pricing",
            "packaging"
        ]

        keyword = next(
            (
                term for term in search_terms
                if term in query
            ),
            None
        )

        if keyword:
            result = search_feedback_tool(keyword)
        else:
            result = []

        return {
            "answer": (
                f"Found {len(result)} matching feedback records."
                if result
                else "No matching feedback records found."
            ),
            "tool_used": "search_feedback_tool",
            "evidence": result
        }

    # 5. Default memory summary
    result = get_memory_summary()

    answer = (
        f"Your feedback memory contains "
        f"{result['total_feedback']} records.\n"
        f"Sentiment distribution: "
        f"{result['sentiment_distribution']}\n"
        f"Priority distribution: "
        f"{result['priority_distribution']}"
    )

    return {
        "answer": answer,
        "tool_used": "get_memory_summary",
        "evidence": result
    }


def get_agent_capabilities():
    return {
        "description": (
            "A Python-based feedback intelligence agent "
            "that selects analysis tools and retrieves stored evidence."
        ),
        "tools": get_available_tools()
    }
