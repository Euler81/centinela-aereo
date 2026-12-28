import sqlite3

import cv2
import numpy as np

from src.pipeline import Pipeline
from src.storage.manager import Storage


def test_pipeline_end_to_end(tmp_path):
    video_path = str(tmp_path / 'test.avi')
    db_path = str(tmp_path / 'test.db')
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    # Más cuadros que WARMUP_FRAMES (30)
    for i in range(40):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        cv2.rectangle(frame, (50+min(i,10), 50+min(i,10)), (55+min(i,10), 55+min(i,10)), (255, 255, 255), -1)
        out.write(frame)
    out.release()
    
    # Inyectar DB temporal al pipeline
    class PipelineTest(Pipeline):
        def __init__(self, video_source, db_path):
            super().__init__(video_source)
            self.storage = Storage(db_path)
            
    pipeline = PipelineTest(video_path, db_path)
    frames, duration, rid = pipeline.run(run_id='test_pipeline')
    assert frames == 40
    
    with sqlite3.connect(db_path) as conn:
        count = conn.execute('SELECT COUNT(*) FROM detections WHERE run_id = ?', ('test_pipeline',)).fetchone()[0]
    assert count > 0
