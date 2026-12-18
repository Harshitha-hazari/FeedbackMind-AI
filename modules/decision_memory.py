
from database.db import get_connection


def initialize_decision_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_category TEXT NOT NULL,
            decision_text TEXT NOT NULL,
            expected_outcome TEXT,
            actual_outcome TEXT,
            status TEXT DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_decision(
    issue_category,
    decision_text,
    expected_outcome
):
    if not issue_category.strip():
        raise ValueError("Issue category is required.")

    if not decision_text.strip():
        raise ValueError("Decision description is required.")

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO decisions (
            issue_category,
            decision_text,
            expected_outcome
        )
        VALUES (?, ?, ?)
    """, (
        issue_category.strip(),
        decision_text.strip(),
        expected_outcome.strip()
    ))

    decision_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return decision_id


def get_all_decisions():
    connection = get_connection()

    records = connection.execute("""
        SELECT *
        FROM decisions
        ORDER BY created_at DESC, id DESC
    """).fetchall()

    connection.close()

    return [dict(record) for record in records]


def update_decision_outcome(decision_id, actual_outcome):
    if not actual_outcome.strip():
        raise ValueError("Please enter the observed outcome.")

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE decisions
        SET actual_outcome = ?,
            status = 'REVIEWED',
            reviewed_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (
        actual_outcome.strip(),
        decision_id
    ))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    return updated > 0
