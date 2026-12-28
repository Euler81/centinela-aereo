import os
import sqlite3

from src.config import DB_PATH
from src.pipeline import Pipeline
from src.storage.manager import Storage


def test_pipeline_end_to_end(tmp_path):
    video_path = str(tmp_path / 'test.avi')
    import cv2
    import numpy as np
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    for i in range(10):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        cv2.rectangle(frame, (50+i, 50+i), (55+i, 55+i), (255, 255, 255), -1)
        out.write(frame)
    out.release()
    
    pipeline = Pipeline(video_source=video_path)
    frames, duration, _ = pipeline.run(run_id='test_pipeline')
    assert frames == 10
    assert duration > 0
    
    storage = Storage(DB_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute('SELECT COUNT(*) FROM detections WHERE run_id = ?', ('test_pipeline',)).fetchone()[0]
    assert count > 0

def test_storage_and_export(tmp_path):
    db_file = tmp_path / 'test.db'
    storage = Storage(db_path=str(db_file))
    
    data = {
        'run_id': 'test_run', 'frame': 1, 't': 0.1, 'track_id': 1,
        'x': 10.0, 'y': 10.0, 'w': 5.0, 'h': 5.0, 'class': 'drone',
        'confidence': 0.9, 'source': 'test'
    }
    storage.save_detection(data)
    
    csv_file = tmp_path / 'export.csv'
    storage.export_csv('test_run', str(csv_file))
    
    assert os.path.exists(csv_file)
    import pandas as pd
    df = pd.read_csv(csv_file)
    assert len(df) == 1
    assert df['run_id'].iloc[0] == 'test_run'
