import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def _query(db_path, sql, params=()):
    with closing(sqlite3.connect(db_path)) as conn:
        return pd.read_sql(sql, conn, params=params)


def get_run_ids(db_path):
    """Ejecuciones registradas, de la más nueva a la más vieja."""
    if not Path(db_path).exists():
        return []
    frame = _query(db_path, 'SELECT run_id FROM detections GROUP BY run_id ORDER BY MAX(rowid) DESC')
    return frame['run_id'].tolist()


def get_tracks(db_path, run_id):
    # Ajustar consulta para incluir alertas
    return _query(db_path,
                  'SELECT track_id, t_start, t_end, t_end - t_start AS duration_s, class, '
                  'direction_deg, speed_px_s, alert FROM tracks WHERE run_id = ? '
                  'ORDER BY duration_s DESC', (run_id,))



def get_alerts(db_path, run_id):
    """Alertas registradas para una ejecución."""
    if _query(db_path, "SELECT name FROM sqlite_master WHERE name = 'alerts'").empty:
        return pd.DataFrame(columns=['track_id', 'frame', 'class'])
    return _query(db_path, 'SELECT track_id, frame, class FROM alerts WHERE run_id = ?', (run_id,))

def get_trajectories(db_path, run_id):
    """Puntos de los tracks validados (los que están en la tabla tracks)."""
    return _query(db_path,
                  'SELECT d.track_id, d.frame, d.t, d.x, d.y FROM detections d '
                  'JOIN tracks k ON k.run_id = d.run_id AND k.track_id = d.track_id '
                  'WHERE d.run_id = ? ORDER BY d.track_id, d.frame', (run_id,))
