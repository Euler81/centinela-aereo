import os
import subprocess
import sys

import cv2
import numpy as np


def test_pipeline_cli_output(tmp_path):
    video_path = str(tmp_path / 'sintetico.avi')
    db_path = str(tmp_path / 'test.db')
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    # Generar > 30 frames (WARMUP)
    for i in range(100):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        if i > 30:
            cv2.rectangle(frame, (50, 50), (55, 55), (255, 255, 255), -1)
        out.write(frame)
    out.release()
    
    env = os.environ.copy()
    env['DB_PATH'] = db_path
    
    result = subprocess.run([sys.executable, '-m', 'src.pipeline', '--source', video_path], 
                            env=env, capture_output=True, text=True, check=False)
    assert result.returncode == 0
    assert 'FPS Video: 30.00' in result.stdout
    assert 'Tracks:' in result.stdout
