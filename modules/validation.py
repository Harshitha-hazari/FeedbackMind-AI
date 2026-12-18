import re


MAX_FEEDBACK_LENGTH = 5000
MAX_BATCH_SIZE = 1000


def validate_feedback(text):
    if not isinstance(text, str):
        return False, "Feedback must be text."

    text = text.strip()

    if not text:
        return False, "Feedback cannot be empty."

    if len(text) > MAX_FEEDBACK_LENGTH:
        return False, "Feedback exceeds the 5000-character limit."

    if not re.search(r"[A-Za-z0-9]", text):
        return False, "Feedback must contain readable text."

    return True, "Valid feedback."


def validate_feedback_batch(feedback_list):
    if not isinstance(feedback_list, list):
        return False, "Input must be a list."

    if not feedback_list:
        return False, "No feedback records provided."

    if len(feedback_list) > MAX_BATCH_SIZE:
        return False, "Maximum batch size is 1000 records."

    for index, feedback in enumerate(feedback_list):
        valid, message = validate_feedback(feedback)

        if not valid:
            return False, f"Record {index + 1}: {message}"

    return True, "Valid batch."


def validate_search_keyword(keyword):
    if not isinstance(keyword, str):
        return False, "Search keyword must be text."

    keyword = keyword.strip()

    if len(keyword) < 2:
        return False, "Enter at least two characters."

    if len(keyword) > 100:
        return False, "Search keyword is too long."

    return True, "Valid keyword."