import subprocess
import sys


def test_pipeline_cli_success(tmp_path):
    video_path = str(tmp_path / 'test.avi')
    import cv2
    import numpy as np
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(video_path, fourcc, 30.0, (100, 100))
    for i in range(10):
        frame = np.full((100, 100, 3), 128, dtype=np.uint8)
        out.write(frame)
    out.release()
    
    result = subprocess.run([sys.executable, '-m', 'src.pipeline', '--source', video_path], check=False, capture_output=True, text=True)
    assert result.returncode == 0
    assert 'Cuadros procesados: 10' in result.stdout

def test_pipeline_cli_failure():
    result = subprocess.run([sys.executable, '-m', 'src.pipeline', '--source', 'no_existe.avi'], check=False, capture_output=True, text=True)
    assert result.returncode == 1
    assert 'Error: Video no encontrado' in result.stdout
