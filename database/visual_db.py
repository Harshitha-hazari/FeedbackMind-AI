
import json
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "feedbackmind.db"
IMAGE_DIR = BASE_DIR / "data" / "visual_uploads"


def initialize_visual_database():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS visual_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                complaint TEXT NOT NULL,
                image_path TEXT NOT NULL,
                text_analysis TEXT,
                visual_analysis TEXT,
                vision_model TEXT,
                created_at TEXT NOT NULL
            )
        """)


def save_visual_case(image_file, result):
    if not result.get("success"):
        raise ValueError("Cannot save an unsuccessful visual analysis.")

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    image_name = getattr(image_file, "name", "product.jpg")
    extension = Path(image_name).suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        extension = ".jpg"

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = IMAGE_DIR / filename

    image_bytes = image_file.getvalue()

    if not image_bytes:
        raise ValueError("Uploaded image is empty.")

    try:
        image_path.write_bytes(image_bytes)

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute("""
                INSERT INTO visual_cases (
                    product_name,
                    complaint,
                    image_path,
                    text_analysis,
                    visual_analysis,
                    vision_model,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                result["product_name"],
                result["customer_complaint"],
                str(image_path.relative_to(BASE_DIR)),
                json.dumps(result["text_analysis"], default=str),
                result["visual_analysis"],
                result["vision_model"],
                datetime.now().isoformat(timespec="seconds")
            ))

            return cursor.lastrowid

    except Exception:
        if image_path.exists():
            image_path.unlink()
        raise


def get_all_visual_cases():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM visual_cases
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_visual_case_count():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM visual_cases"
        ).fetchone()[0]
