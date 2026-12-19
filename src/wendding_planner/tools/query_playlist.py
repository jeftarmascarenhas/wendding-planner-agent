from pathlib import Path
from langchain.tools import tool
import sqlite3
import json

# Database
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "resources" / "Chinook.db"

@tool
def query_playlist_db(query: str) -> str:

    """Query the database for playlist information"""

    try:
        # uri=True with mode=ro prevents accidental writes or creating empty files
        with sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query)
            rows = [dict(row) for row in cursor.fetchall()]
            return json.dumps(rows, default=str)
    except Exception as e:
        return f"Error querying database: {e}"
