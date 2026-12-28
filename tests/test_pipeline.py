import sqlite3

import cv2
import numpy as np

from src.config import WARMUP_FRAMES
from src.pipeline import Pipeline
from src.storage.manager import Storage


def test_pipeline_end_to_end(tmp_path):
    video_path = str(tmp_path / 'test.avi')
    db_path = str(tmp_path / 'test.db')
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    # WARMUP_FRAMES = 30. Creamos 50 frames total.
    total_frames = 50
    for i in range(total_frames):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        # Movimiento empieza después del warmup (frame 30)
        if i > WARMUP_FRAMES:
            cv2.rectangle(frame, (50, 50), (55, 55), (255, 255, 255), -1)
        out.write(frame)
    out.release()
    
    class PipelineTest(Pipeline):
        def __init__(self, video_source, db_path):
            super().__init__(video_source)
            self.storage = Storage(db_path)
            
    pipeline = PipelineTest(video_path, db_path)
    frames, duration, rid = pipeline.run(run_id='test_pipeline')
    assert frames == total_frames
    
    with sqlite3.connect(db_path) as conn:
        count = conn.execute('SELECT COUNT(*) FROM detections WHERE run_id = ?', ('test_pipeline',)).fetchone()[0]
    assert count > 0
