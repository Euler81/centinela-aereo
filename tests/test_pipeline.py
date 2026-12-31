import sqlite3

import cv2
import numpy as np

from src.config import WARMUP_FRAMES
from src.pipeline import Pipeline


def make_video(path, frames=100):
    """Clip SINTÉTICO: un punto que se mueve después del calentamiento."""
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'MJPG'), 30.0, (320, 240))
    assert out.isOpened()
    for i in range(frames):
        frame = np.full((240, 320, 3), 128, dtype=np.uint8)
        if i >= WARMUP_FRAMES + 5:
            x = 20 + (i - WARMUP_FRAMES) * 3
            cv2.rectangle(frame, (x, 100), (x + 7, 107), (255, 255, 255), -1)
        out.write(frame)
    out.release()


def test_pipeline_end_to_end(tmp_path):
    video = tmp_path / 'test.avi'
    database = tmp_path / 'test.db'
    # Asegurar valores por defecto en pruebas sin depender del .env externo
    from src import config
    config.MIN_TRACK_FRAMES = 5
    config.DB_PATH = str(tmp_path / 'test.db')

    make_video(video)

    frames, _, run_id, tracks = Pipeline(str(video), str(database)).run()

    assert frames == 100
    assert len(tracks) == 1
    assert tracks[0]['frames'] >= 55
    with sqlite3.connect(database) as conn:
        rows = conn.execute('SELECT direction_deg, speed_px_s FROM tracks WHERE run_id = ?',
                            (run_id,)).fetchall()
        width = conn.execute('SELECT MIN(w) FROM detections').fetchone()[0]
    assert len(rows) == 1
    direction, speed = rows[0]
    assert direction < 5 or direction > 355
    assert 80 < speed < 100
    assert width > 0
