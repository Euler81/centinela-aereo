import cv2
import numpy as np

from src.pipeline import Pipeline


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
    fps = pipeline.run(run_id='test_pipeline')
    assert fps > 0
