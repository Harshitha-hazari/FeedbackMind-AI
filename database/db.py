
import sqlite3
import json
import ast
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "feedbackmind.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def parse_aspects(value):
    """Read both old Python-list and new JSON records."""
    if not value:
        return []

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return []


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            feedback_text TEXT NOT NULL,
            sentiment TEXT,
            priority TEXT,
            aspects TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_feedback(feedback):
    connection = get_connection()

    sentiment = feedback.get("overall_sentiment", {})
    if isinstance(sentiment, dict):
        sentiment = sentiment.get("label", "NEUTRAL")

    urgency = feedback.get("urgency", {})
    if isinstance(urgency, dict):
        priority = urgency.get("priority", "LOW")
    else:
        priority = feedback.get("priority", "LOW")

    aspects = feedback.get("aspects", [])

    cursor = connection.execute("""
        INSERT INTO feedback (
            customer_id, feedback_text, sentiment, priority, aspects
        ) VALUES (?, ?, ?, ?, ?)
    """, (
        feedback.get("customer_id"),
        feedback.get("feedback"),
        sentiment,
        priority,
        json.dumps(aspects)
    ))

    feedback_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return feedback_id


def get_all_feedback():
    connection = get_connection()

    records = connection.execute("""
        SELECT * FROM feedback
        ORDER BY created_at DESC, id DESC
    """).fetchall()

    connection.close()

    results = []

    for record in records:
        item = dict(record)
        item["aspects"] = parse_aspects(item["aspects"])
        results.append(item)

    return results


def get_feedback_count():
    connection = get_connection()

    count = connection.execute(
        "SELECT COUNT(*) FROM feedback"
    ).fetchone()[0]

    connection.close()

    return count


def get_feedback_by_id(feedback_id):
    connection = get_connection()

    record = connection.execute(
        "SELECT * FROM feedback WHERE id = ?",
        (feedback_id,)
    ).fetchone()

    connection.close()

    if record is None:
        return None

    item = dict(record)
    item["aspects"] = parse_aspects(item["aspects"])

    return item


def search_feedback(keyword):
    connection = get_connection()

    records = connection.execute("""
        SELECT * FROM feedback
        WHERE feedback_text LIKE ?
        ORDER BY created_at DESC, id DESC
    """, (f"%{keyword}%",)).fetchall()

    connection.close()

    results = []

    for record in records:
        item = dict(record)
        item["aspects"] = parse_aspects(item["aspects"])
        results.append(item)

    return results
