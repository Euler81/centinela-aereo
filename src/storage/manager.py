import sqlite3

import pandas as pd

from src.config import DB_PATH


class Storage:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        with self.conn:
            self.conn.execute('CREATE TABLE IF NOT EXISTS detections (run_id TEXT, frame INTEGER, t REAL, track_id INTEGER, x REAL, y REAL, w REAL, h REAL, class TEXT, confidence REAL, source TEXT)')
            self.conn.execute('CREATE TABLE IF NOT EXISTS tracks (run_id TEXT, track_id INTEGER, t_start REAL, t_end REAL, class TEXT, confidence REAL, direction_deg REAL, speed_px_s REAL, alert INTEGER)')
            self.conn.execute('CREATE TABLE IF NOT EXISTS alerts (run_id TEXT, track_id INTEGER, frame INTEGER, class TEXT, alert_time REAL)')
            self.conn.commit()

    def save_detection(self, data):
        self.conn.execute('INSERT INTO detections VALUES (?,?,?,?,?,?,?,?,?,?,?)', tuple(data.values()))
        self.conn.commit()

    def save_detections(self, detections_list):
        self.conn.executemany('INSERT INTO detections VALUES (?,?,?,?,?,?,?,?,?,?,?)', [tuple(d.values()) for d in detections_list])
        self.conn.commit()

    def save_track(self, track_data):
        self.conn.execute('INSERT INTO tracks VALUES (?,?,?,?,?,?,?,?,?)', tuple(track_data.values()))
        self.conn.commit()

    def save_alert(self, alert_data):
        self.conn.execute('INSERT INTO alerts VALUES (?,?,?,?,?)', tuple(alert_data.values()))
        self.conn.commit()

    def get_alert_for_track(self, run_id, track_id):
        cursor = self.conn.execute('SELECT * FROM alerts WHERE run_id = ? AND track_id = ?', (run_id, track_id))
        return cursor.fetchone()

    def export_csv(self, run_id, output_path):
        df = pd.read_sql('SELECT * FROM detections WHERE run_id = ?', self.conn, params=(run_id,))
        df.to_csv(output_path, index=False)
        return output_path
