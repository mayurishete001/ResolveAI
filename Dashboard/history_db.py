
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "conversation_history.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
            )
        """)


def save_conversation(messages):
    if not messages:
        return None

    title = next(
        (m["content"][:60] for m in messages if m["role"] == "user"),
        "New Conversation"
    )

    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO conversations (title, created_at) VALUES (?, ?)",
            (title, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

        conversation_id = cursor.lastrowid

        for message in messages:
            conn.execute(
                """INSERT INTO messages
                (conversation_id, role, content)
                VALUES (?, ?, ?)""",
                (conversation_id, message["role"], message["content"])
            )

    return conversation_id


def get_all_conversations():
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, title, created_at FROM conversations ORDER BY id DESC"
        ).fetchall()


def get_conversation_messages(conversation_id):
    with get_connection() as conn:
        return conn.execute(
            """SELECT role, content FROM messages
            WHERE conversation_id = ? ORDER BY id""",
            (conversation_id,)
        ).fetchall()
def get_analytics():
    with get_connection() as conn:

        total_conversations = conn.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]

        total_queries = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE role = 'user'"
        ).fetchone()[0]

        total_responses = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE role = 'assistant'"
        ).fetchone()[0]

    return {
        "total_conversations": total_conversations,
        "total_queries": total_queries,
        "total_responses": total_responses
    }
def get_daily_conversations():

    import pandas as pd

    with get_connection() as conn:

        data = conn.execute("""
            SELECT
                DATE(created_at) AS date,
                COUNT(*) AS conversations
            FROM conversations
            GROUP BY DATE(created_at)
            ORDER BY date
        """).fetchall()

    df = pd.DataFrame(
        data,
        columns=["Date", "Conversations"]
    )

    return df
def get_frequent_queries():

    import pandas as pd

    with get_connection() as conn:

        data = conn.execute("""
            SELECT content, COUNT(*) AS frequency
            FROM messages
            WHERE role = 'user'
            GROUP BY content
            ORDER BY frequency DESC
            LIMIT 10
        """).fetchall()

    df = pd.DataFrame(
        data,
        columns=["Customer Query", "Frequency"]
    )

    return df