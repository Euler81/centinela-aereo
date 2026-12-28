import os
import cv2
import numpy as np
import sqlite3
from src.pipeline import Pipeline
from src.storage.manager import Storage
from src.config import DB_PATH

def test_pipeline_end_to_end(tmp_path):
    video_path = str(tmp_path / 'test.avi')
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    for i in range(10):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        cv2.rectangle(frame, (50+i, 50+i), (55+i, 55+i), (255, 255, 255), -1)
        out.write(frame)
    out.release()
    
    pipeline = Pipeline(video_source=video_path)
    frames, duration = pipeline.run(run_id='test_pipeline')
    assert frames == 10
    assert duration > 0
    
    storage = Storage(DB_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute('SELECT COUNT(*) FROM detections WHERE run_id = ?', ('test_pipeline',)).fetchone()[0]
    assert count > 0
