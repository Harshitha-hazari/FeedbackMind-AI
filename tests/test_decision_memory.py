
from modules.decision_memory import (
    initialize_decision_table,
    save_decision,
    get_all_decisions,
    update_decision_outcome
)


def test_decision_storage():
    initialize_decision_table()

    decision_id = save_decision(
        "Delivery",
        "Investigate repeated delivery delays.",
        "Reduce delivery-related complaints."
    )

    assert decision_id > 0


def test_decision_retrieval():
    records = get_all_decisions()

    assert len(records) > 0
    assert "issue_category" in records[0]
    assert "decision_text" in records[0]


def test_decision_outcome_update():
    records = get_all_decisions()

    decision_id = records[0]["id"]

    result = update_decision_outcome(
        decision_id,
        "The delivery process was reviewed."
    )

    assert result is True

    updated_records = get_all_decisions()

    updated = next(
        record for record in updated_records
        if record["id"] == decision_id
    )

    assert updated["status"] == "REVIEWED"
    assert updated["actual_outcome"] == (
        "The delivery process was reviewed."
    )
