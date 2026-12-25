"""Migrations must work on a new database and on one from before they existed."""

import os
import sqlite3
import subprocess
import sys

import pytest


def upgrade(path):
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        env={**os.environ, "DATABASE_URL": f"sqlite:///{path.as_posix()}"},
        check=True,
        capture_output=True,
    )


@pytest.mark.parametrize("legacy", [False, True])
def test_upgrade(tmp_path, legacy):
    path = tmp_path / "app.db"
    db = sqlite3.connect(path)
    if legacy:
        db.execute("CREATE TABLE wardrobe_items (id VARCHAR PRIMARY KEY, user_id VARCHAR)")
        db.execute("INSERT INTO wardrobe_items VALUES ('1', 'test-user')")
        db.execute("CREATE TABLE outfit_recommendations (id VARCHAR, user_id VARCHAR, created_at)")
        db.commit()
    upgrade(path)
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"wardrobe_items", "outfit_recommendations", "user_profiles"} <= tables
    assert db.execute("SELECT count(*) FROM wardrobe_items").fetchone() == (int(legacy),)
    db.close()
