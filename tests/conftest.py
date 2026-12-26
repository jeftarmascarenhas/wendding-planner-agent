from pathlib import Path
import sqlite3
from types import ModuleType
from typing import Protocol
import pytest


class CreateSqliteDbFn(Protocol):
    def __call__(self, sql_script: str, db_name: str = "test.db") -> Path: ...


class PatchToolDbFn(Protocol):
    def __call__(
        self,
        target_module: ModuleType,
        sql: str,
        db_name: str = "test.db",
        attr_name: str = "DB_PATH",
    ) -> Path: ...


@pytest.fixture
def create_sqlite_db(tmp_path: Path) -> CreateSqliteDbFn:
    def _factory(sql_script: str, db_name: str = "test.db") -> Path:
        db_file = tmp_path / db_name
        conn = None
        try:
            conn = sqlite3.connect(db_file)
            conn.executescript(sql_script)
            conn.commit()
            return db_file
        except sqlite3.Error:
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()

    return _factory


@pytest.fixture
def patch_tool_db(
    create_sqlite_db: CreateSqliteDbFn,
    monkeypatch: pytest.MonkeyPatch,
) -> PatchToolDbFn:
    """
    Cria um banco SQLite temporário e injeta o caminho no atributo DB_PATH
    de qualquer módulo de tool passado como parâmetro.
    """
    def _setup(
        target_module: ModuleType,
        sql: str,
        db_name: str = "test.db",
        attr_name: str = "DB_PATH",
    ) -> Path:
        db_file = create_sqlite_db(sql, db_name=db_name)
        monkeypatch.setattr(target_module, attr_name, db_file)
        return db_file

    return _setup