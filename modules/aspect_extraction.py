
import re

ASPECT_KEYWORDS = {
    "Delivery": [
        "delivery", "shipping", "shipment", "courier",
        "late delivery", "delivered", "tracking",
        "package", "parcel"
    ],

    "Product Quality": [
        "quality", "damaged", "broken", "defective",
        "material", "durability", "product",
        "manufacturing", "poor quality"
    ],

    "Pricing": [
        "price", "pricing", "expensive", "cost",
        "discount", "offer", "overpriced", "cheap"
    ],

    "Payment": [
        "payment", "transaction", "checkout",
        "card", "upi", "payment gateway",
        "charged", "billing"
    ],

    "Refund": [
        "refund", "money back", "reimbursement",
        "return money", "refund process"
    ],

    "Customer Support": [
        "support", "customer service", "representative",
        "helpdesk", "agent", "response",
        "responded", "call center"
    ],

    "User Experience": [
        "website", "application", "app", "interface",
        "navigation", "login", "loading",
        "user experience", "usability"
    ],

    "Packaging": [
        "packaging", "package condition",
        "box", "wrapped", "packing"
    ]
}




def split_sentences(text: str) -> list:
    """
    Split a review into smaller opinion clauses.
    """

    parts = re.split(
        r'(?<=[.!?])\s+|\s+\b(?:but|however|although|whereas)\b\s+|;\s*',
        text.strip(),
        flags=re.IGNORECASE
    )

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]



def extract_aspects(text: str) -> list:
    """
    Find all matching aspects and the sentences
    that provide evidence for each aspect.
    """

    if not isinstance(text, str) or not text.strip():
        return []

    results = {}

    sentences = split_sentences(text)

    for sentence in sentences:
        sentence_lower = sentence.lower()

        for aspect, keywords in ASPECT_KEYWORDS.items():

            matched = any(
                re.search(
                    r'(?<!\w)' + re.escape(keyword) + r'(?!\w)',
                    sentence_lower
                )
                for keyword in keywords
            )

            if matched:
                results.setdefault(aspect, [])

                if sentence not in results[aspect]:
                    results[aspect].append(sentence)

    return [
        {
            "aspect": aspect,
            "evidence": evidence
        }
        for aspect, evidence in results.items()
    ]
