import cv2
import numpy as np

from src.config import WARMUP_FRAMES
from src.pipeline import Pipeline


class FakeCamera:
    """Cámara SINTÉTICA: un punto que se mueve después del calentamiento."""

    def __init__(self, source):
        assert source == 0
        self.i = 0

    def isOpened(self):
        return True

    def get(self, _):
        return 0.0

    def read(self):
        if self.i >= 80:
            return False, None
        frame = np.full((240, 320, 3), 128, dtype=np.uint8)
        if self.i >= WARMUP_FRAMES + 5:
            x = 20 + (self.i - WARMUP_FRAMES) * 3
            cv2.rectangle(frame, (x, 100), (x + 7, 107), (255, 255, 255), -1)
        self.i += 1
        return True, frame

    def release(self):
        pass


def test_live_camera(tmp_path, monkeypatch):
    monkeypatch.setattr(cv2, 'VideoCapture', FakeCamera)

    frames, _, _, tracks = Pipeline('0', str(tmp_path / 'live.db')).run()

    assert frames == 80
    assert len(tracks) == 1


def test_show_quits_with_q(tmp_path, monkeypatch):
    monkeypatch.setattr(cv2, 'VideoCapture', FakeCamera)
    monkeypatch.setattr(cv2, 'imshow', lambda *args: None)
    monkeypatch.setattr(cv2, 'destroyAllWindows', lambda: None)
    monkeypatch.setattr(cv2, 'waitKey', lambda _: ord('q'))

    frames = Pipeline('0', str(tmp_path / 'live.db')).run(show=True)[0]

    assert frames == 1
