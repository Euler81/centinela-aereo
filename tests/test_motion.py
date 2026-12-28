import cv2
import numpy as np

from src.detection.motion import MotionDetector


def test_motion_detection_quiet_background():
    detector = MotionDetector(history=1, var_threshold=16)
    bg = np.full((100, 100, 3), 128, dtype=np.uint8)
    for _ in range(5):
        detector.detect(bg)
    detections, _ = detector.detect(bg)
    assert len(detections) == 0

def test_motion_detection_moving_point():
    detector = MotionDetector(history=1, var_threshold=16)
    width, height = 100, 100
    for _ in range(5):
        detector.detect(np.full((height, width, 3), 128, dtype=np.uint8))
    frame = np.full((height, width, 3), 128, dtype=np.uint8)
    cv2.rectangle(frame, (50, 50), (55, 55), (255, 255, 255), -1)
    detections, _ = detector.detect(frame)
    assert len(detections) > 0
    box = detections[0]['box']
    assert 48 <= box[0] <= 52
    assert 48 <= box[1] <= 52
    assert 3 <= box[2] <= 7
    assert 3 <= box[3] <= 7
