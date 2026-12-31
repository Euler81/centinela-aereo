import sqlite3

from src.analysis.dashboard_data import get_alerts


def test_old_database_without_alerts_table(tmp_path):
    db = tmp_path / 'old.db'
    sqlite3.connect(db).close()

    assert get_alerts(db, 'run').empty
