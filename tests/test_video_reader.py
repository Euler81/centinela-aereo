import os

import cv2
import numpy as np
import pytest

from src.video.reader import VideoReader


def create_synthetic_video(path, num_frames=10, width=640, height=480):
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(path, fourcc, 30.0, (width, height))
    for i in range(num_frames):
        # Crear un cuadro con un patrón para diferenciar
        frame = np.full((height, width, 3), i * 20, dtype=np.uint8)
        out.write(frame)
    out.release()
    return os.path.exists(path)

def test_video_reader_success(tmp_path):
    video_path = str(tmp_path / "test.avi")
    assert create_synthetic_video(video_path)
    
    reader = VideoReader(video_path)
    frames = list(reader)
    reader.close()
    
    assert len(frames) == 10
    assert frames[0].shape == (480, 640, 3)

def test_video_reader_nonexistent():
    with pytest.raises(FileNotFoundError):
        VideoReader("archivo_inexistente.avi")
