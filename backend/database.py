import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "reviews.db"


def init_db():
    """Create the reviews table if it does not exist."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                reason TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        connection.commit()


def save_review(text: str, sentiment: str, reason: str, timestamp: str):
    """Save a sentiment-analyzed review into the local SQLite database."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO reviews (text, sentiment, reason, timestamp) VALUES (?, ?, ?, ?)",
            (text, sentiment, reason, timestamp),
        )
        connection.commit()


def get_all_reviews():
    """Read all stored reviews from the database."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        cursor.execute("SELECT text, sentiment, reason, timestamp FROM reviews ORDER BY id DESC")
        rows = cursor.fetchall()
    return [dict(row) for row in rows]
