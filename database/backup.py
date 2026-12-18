import sqlite3
from datetime import datetime
from pathlib import Path

from database.db import DB_PATH


BACKUP_DIR = Path(__file__).resolve().parent.parent / "backups"


def create_database_backup():
    if not DB_PATH.exists():
        raise FileNotFoundError("Database file does not exist.")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_path = BACKUP_DIR / f"feedbackmind_backup_{timestamp}.db"

    source = sqlite3.connect(DB_PATH)
    destination = sqlite3.connect(backup_path)

    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()

    return str(backup_path)


def verify_database_backup(backup_path):
    path = Path(backup_path)

    if not path.exists():
        return False

    connection = sqlite3.connect(path)

    try:
        result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()

        return result is not None and result[0] == "ok"

    finally:
        connection.close()