import os
import sqlite3
from datetime import datetime, timezone

from passlib.context import CryptContext

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

USERS = [
    ("admin", "admin"),
    ("cliente", "cliente123"),
]

PREDICTIONS = [
    ("admin", "My laptop does not turn on after the last update.", "Technical issue"),
    ("admin", "I was charged twice for the same order.", "Billing inquiry"),
    ("cliente", "I want to cancel my subscription.", "Cancellation request"),
]


def create_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            hashed_password TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL REFERENCES users(id),
            text TEXT NOT NULL,
            intent TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    for username, password in USERS:
        cursor.execute(
            "INSERT INTO users (username, hashed_password) VALUES (?, ?)",
            (username, pwd_context.hash(password)),
        )

    now = datetime.now(timezone.utc).isoformat()
    for username, text, intent in PREDICTIONS:
        owner_id = cursor.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()[0]
        cursor.execute(
            "INSERT INTO predictions (owner_id, text, intent, created_at) VALUES (?, ?, ?, ?)",
            (owner_id, text, intent, now),
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_db()
    print(f"Banco criado em {DB_PATH}")
