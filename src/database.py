
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "reel_insights.db"

def get_connection():
    """
    Create and return a connection to the SQLite database.
    """
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )
    conn = sqlite3.connect(DB_PATH)
    return conn


def test_connection():
    """
    Test the database connection.
    """
    conn = get_connection()
    print("Database connected successfully!")
    conn.close()

if __name__ == "__main__":
    test_connection()
