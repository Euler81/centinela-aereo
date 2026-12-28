import sqlite3

import pandas as pd


def get_run_ids(db_path):
    with sqlite3.connect(db_path) as conn:
        try:
            df = pd.read_sql('SELECT run_id FROM runs', conn)
            return df['run_id'].unique()
        except pd.errors.DatabaseError:
            return []

def get_tracks(db_path, run_id):
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql('SELECT * FROM tracks WHERE run_id = ?', conn, params=(run_id,))

def get_detections(db_path, run_id, track_id):
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql('SELECT * FROM detections WHERE run_id = ? AND track_id = ?', conn, params=(run_id, track_id))
