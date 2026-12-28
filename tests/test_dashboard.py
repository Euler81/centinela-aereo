import sqlite3

from app.data_logic.dashboard_data import get_tracks


def test_dashboard_data(tmp_path):
    db_path = tmp_path / 'test.db'
    with sqlite3.connect(db_path) as conn:
        conn.execute('CREATE TABLE tracks (run_id TEXT, track_id INTEGER, t_start REAL, t_end REAL, class TEXT, confidence REAL, direction_deg REAL, speed_px_s REAL, alert INTEGER)')
        conn.execute('INSERT INTO tracks VALUES (?,?,?,?,?,?,?,?,?)', ('test_run', 1, 0, 10, 'no identificado', 1.0, 0, 0, 0))
        conn.commit()
    
    tracks = get_tracks(str(db_path), 'test_run')
    assert len(tracks) == 1
