import sqlite3

from database.backup import (
    create_database_backup,
    verify_database_backup
)


def test_database_backup():
    backup_path = create_database_backup()

    assert backup_path.endswith(".db")
    assert verify_database_backup(backup_path) is True


def test_invalid_backup():
    assert verify_database_backup(
        "backups/nonexistent_database.db"
    ) is False