import json
import pytest

from wendding_planner.tools import query_playlist

CHINOOK_SQL = """
CREATE TABLE Track (Name TEXT, Milliseconds INTEGER, UnitPrice REAL);
INSERT INTO Track VALUES ('Blue in Green', 327000, 0.99);
"""

@pytest.fixture
def playlist_db(create_sqlite_db, monkeypatch):
    def _setup(sql: str = CHINOOK_SQL):
        db_file = create_sqlite_db(sql, db_name="test_chinook.db")
        monkeypatch.setattr(query_playlist, "DB_PATH", db_file)
        return db_file
    
    return _setup

def test_query_playlist_db_returns_valid_json(playlist_db):

    playlist_db()

    raw_result = query_playlist.query_playlist_db.invoke(
        {"query": "SELECT Name, UnitPrice FROM Track"}
    )
    
    parsed = json.loads(raw_result)

    assert len(parsed) == 1
    assert parsed[0] == {"Name": "Blue in Green", "UnitPrice": 0.99}
