
from collections import Counter

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from modules.aspect_extraction import extract_aspects


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model = None


# Additional patterns to identify issue categories
# even when the existing aspect extractor misses them.

ISSUE_PATTERNS = {
    "Delivery": [
        "delivery", "parcel", "shipping", "shipment",
        "courier", "late", "delayed", "not reached",
        "not arrived", "on time", "taking too long",
        "tracking", "package"
    ],

    "Product Quality": [
        "product quality", "damaged", "broken",
        "defective", "poor quality", "stopped working"
    ],

    "User Experience": [
        "application", "mobile app", "website",
        "app crashes", "crashing", "login",
        "interface", "difficult to use"
    ],

    "Payment": [
        "payment", "charged twice", "deducted twice",
        "transaction", "billing"
    ],

    "Refund": [
        "refund", "money back", "reimbursement"
    ],

    "Customer Support": [
        "customer support", "customer service",
        "never responded", "no response", "helpdesk"
    ],

    "Pricing": [
        "expensive", "overpriced", "pricing",
        "hidden charges", "too costly"
    ],

    "Packaging": [
        "packaging", "packing", "broken box"
    ]
}


def get_model():
    """Load the embedding model only once."""

    global _model

    if _model is None:
        _model = SentenceTransformer(
            MODEL_NAME,
            device="cpu"
        )

    return _model


def generate_embeddings(feedback_list: list) -> np.ndarray:
    """Convert feedback into normalized numerical embeddings."""

    if not feedback_list:
        return np.empty((0, 384))

    if not all(
        isinstance(text, str) and text.strip()
        for text in feedback_list
    ):
        raise ValueError(
            "All feedback entries must be non-empty strings."
        )

    model = get_model()

    embeddings = model.encode(
        feedback_list,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings


def identify_issue_categories(feedback: str) -> set:
    """
    Identify issue categories using both the existing
    aspect extractor and additional keyword patterns.
    """

    categories = set()

    # Use existing aspect extraction
    aspects = extract_aspects(feedback)

    for item in aspects:
        categories.add(item["aspect"])

    # Add categories from additional patterns
    text = feedback.lower()

    for category, keywords in ISSUE_PATTERNS.items():

        if any(keyword in text for keyword in keywords):
            categories.add(category)

    return categories


def find_issue_label(feedback_group: list) -> str:
    """Find the most common issue category in a cluster."""

    category_counts = Counter()

    for feedback in feedback_group:
        categories = identify_issue_categories(feedback)

        for category in categories:
            category_counts[category] += 1

    if not category_counts:
        return "Similar Customer Complaints"

    category = category_counts.most_common(1)[0][0]

    return f"{category} Issues"


def cluster_issues(
    feedback_list: list,
    similarity_threshold: float = 0.45
) -> list:
    """
    Group semantically similar feedback.

    Feedback is grouped when:
    1. Its similarity meets the threshold.
    2. It shares at least one identified issue category,
       or both entries have no identified category.

    The category constraint reduces unrelated grouping.
    """

    if not 0 <= similarity_threshold <= 1:
        raise ValueError(
            "Similarity threshold must be between 0 and 1."
        )

    if not feedback_list:
        return []

    if not all(
        isinstance(text, str) and text.strip()
        for text in feedback_list
    ):
        raise ValueError(
            "All feedback entries must be non-empty strings."
        )

    # Generate embeddings
    embeddings = generate_embeddings(feedback_list)

    # Calculate pairwise cosine similarity
    similarity_matrix = cosine_similarity(embeddings)

    number_of_feedback = len(feedback_list)

    # Identify categories for each feedback entry
    categories = [
        identify_issue_categories(feedback)
        for feedback in feedback_list
    ]

    # Each feedback starts in its own cluster
    parent = list(range(number_of_feedback))

    def find_root(index):
        if parent[index] != index:
            parent[index] = find_root(parent[index])

        return parent[index]

    def merge_groups(first, second):

        root_first = find_root(first)
        root_second = find_root(second)

        if root_first != root_second:
            parent[root_second] = root_first

    # Compare every pair of feedback entries
    for i in range(number_of_feedback):

        for j in range(i + 1, number_of_feedback):

            similarity = similarity_matrix[i][j]

            # Check whether categories overlap
            same_category = bool(
                categories[i] & categories[j]
            )

            both_uncategorized = (
                not categories[i] and not categories[j]
            )

            if (
                similarity >= similarity_threshold
                and (same_category or both_uncategorized)
            ):
                merge_groups(i, j)

    # Collect feedback into clusters
    groups = {}

    for index in range(number_of_feedback):

        root = find_root(index)

        if root not in groups:
            groups[root] = []

        groups[root].append(index)

    sorted_groups = sorted(
        groups.values(),
        key=lambda group: group[0]
    )

    clusters = []

    # Prepare final cluster information
    for cluster_number, indices in enumerate(
        sorted_groups,
        start=1
    ):

        feedback_group = [
            feedback_list[index]
            for index in indices
        ]

        # Calculate average pairwise similarity
        if len(indices) > 1:

            pair_similarities = [
                similarity_matrix[i][j]
                for position, i in enumerate(indices)
                for j in indices[position + 1:]
            ]

            average_similarity = round(
                float(np.mean(pair_similarities)),
                4
            )

        else:
            # No comparison exists for a single-item cluster
            average_similarity = None

        clusters.append({
            "cluster_id": cluster_number,
            "issue": find_issue_label(feedback_group),
            "count": len(feedback_group),
            "feedback": feedback_group,
            "average_similarity": average_similarity
        })

    return clusters
