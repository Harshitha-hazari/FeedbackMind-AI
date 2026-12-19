
import re
from modules.visual_memory import search_visual_memory

from modules.tools import (
    get_memory_summary,
    search_feedback_tool,
    cluster_stored_feedback,
    get_urgent_feedback,
    get_feedback_by_category,
    get_recent_feedback,
    get_trend_report
)


CATEGORY_KEYWORDS = {
    "Delivery": ["delivery", "shipping", "shipment"],
    "Product Quality": ["product quality", "quality", "defective product"],
    "Pricing": ["pricing", "price", "expensive", "cost"],
    "Payment": ["payment", "transaction", "charged", "deducted"],
    "Refund": ["refund", "reimbursement", "money back"],
    "Customer Support": [
        "customer support", "customer service",
        "support", "helpdesk"
    ],
    "User Experience": [
        "user experience", "website", "interface",
        "navigation", "usability"
    ],
    "Packaging": ["packaging", "package", "parcel"]
}


def detect_categories(question):
    question_lower = question.lower()
    detected = []

    for category, keywords in CATEGORY_KEYWORDS.items():

        if any(keyword in question_lower for keyword in keywords):
            detected.append(category)

    return detected


def safe_text(value, limit=500):
    """Convert tool output into readable text safely."""

    if isinstance(value, dict):
        return str(value)[:limit]

    if isinstance(value, list):
        return str(value)[:limit]

    return str(value)[:limit]


def run_agent(question):
    """
    Rule-based tool orchestrator.

    Selects one or more existing tools based on
    the user's question and combines their results.
    """

    if not isinstance(question, str) or not question.strip():
        return {
            "answer": "Please enter a question.",
            "tool_used": [],
            "evidence": []
        }

    question = question.strip()
    q = question.lower()

    selected_tools = []
    evidence = []
    answer_parts = []

    def execute(tool_name, function, description):
        try:
            result = function()

            selected_tools.append(tool_name)

            if result is None:
                answer_parts.append(description + ": No data available.")
                return None

            answer_parts.append(
                description + ": " + safe_text(result)
            )

            if isinstance(result, list):
                evidence.extend(result[:5])

            elif isinstance(result, dict):
                evidence.append(result)

            return result

        except Exception as error:
            selected_tools.append(tool_name + " (error)")

            answer_parts.append(
                description + ": Could not retrieve data. "
                + str(error)
            )

            return None

    # 1. Memory summary
    asks_summary = any(word in q for word in [
        "how many", "total feedback", "total records",
        "memory summary", "overall summary",
        "sentiment distribution", "priority distribution",
        "stored records", "database"
    ])

    # 2. Recurring issues and clusters
    asks_clusters = any(word in q for word in [
        "recurring", "repeated", "common issues",
        "common complaints", "clusters", "cluster",
        "frequent problems", "most reported"
    ])

    # 3. Urgent complaints
    asks_urgent = any(word in q for word in [
        "urgent", "critical", "high priority",
        "high-priority", "emergency"
    ])

    # 4. Trend analysis
    asks_trends = any(word in q for word in [
        "trend", "increasing", "decreasing",
        "weekly", "historical", "over time",
        "getting worse", "improving"
    ])

    # 5. Recent records
    asks_recent = any(word in q for word in [
        "recent", "latest", "newest"
    ])

    # 6. Category search
    categories = detect_categories(question)

    # 7. General keyword search
    asks_search = any(word in q for word in [
        "find", "search", "show", "list",
        "complaints", "feedback", "records",
        "about", "related to"
    ])

    # Run every relevant tool, not just the first match.

    if asks_summary:
        execute(
            "get_memory_summary",
            get_memory_summary,
            "Memory summary"
        )

    if asks_clusters:
        execute(
            "cluster_stored_feedback",
            cluster_stored_feedback,
            "Recurring issue clusters"
        )

    if asks_urgent:
        execute(
            "get_urgent_feedback",
            get_urgent_feedback,
            "Urgent feedback"
        )

    if asks_trends:
        execute(
            "get_trend_report",
            get_trend_report,
            "Historical trend report"
        )

    if asks_recent:
        execute(
            "get_recent_feedback",
            get_recent_feedback,
            "Recent feedback"
        )

    if categories:
        for category in categories:
            execute(
                "get_feedback_by_category",
                lambda c=category: get_feedback_by_category(c),
                category + " feedback"
            )

    elif asks_search and not asks_summary:
        # Search using a meaningful phrase from the question.
        cleaned = re.sub(
            r"\b(find|search|show|list|feedback|complaints|"
            r"records|about|related to|the|all|me|please)\b",
            " ",
            q
        )

        keyword = " ".join(cleaned.split())

        if keyword:
            execute(
                "search_feedback_tool",
                lambda: search_feedback_tool(keyword),
                "Matching feedback"
            )

    # If no specific intent was detected, provide a summary.
    if not selected_tools:
        execute(
            "get_memory_summary",
            get_memory_summary,
            "Memory summary"
        )

    if not answer_parts:
        answer = "I could not retrieve any information."
    else:
        answer = "\n\n".join(answer_parts)

    return {
        "answer": answer,
        "tool_used": selected_tools,
        "evidence": evidence
    }


def get_agent_capabilities():
    return {
        "agent_type": "Rule-based tool orchestrator",
        "capabilities": [
            "Memory summary retrieval",
            "Feedback keyword search",
            "Semantic issue clustering",
            "Urgent complaint retrieval",
            "Category-based feedback retrieval",
            "Recent feedback retrieval",
            "Historical trend analysis",
            "Multiple tool selection"
        ]
    }

def retrieve_visual_context(customer_query):

    historical_cases = search_visual_memory(
        customer_query,
        limit=5
    )

    if not historical_cases:
        return {
            "found": False,
            "message": "No related historical visual cases found.",
            "cases": []
        }

    return {
        "found": True,
        "message": (
            f"Found {len(historical_cases)} "
            "potentially related historical visual cases."
        ),
        "cases": historical_cases
    }
