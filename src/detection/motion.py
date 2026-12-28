import cv2

from src.config import MOG2_HISTORY, MOG2_VAR_THRESHOLD


class MotionDetector:
    def __init__(self, history=MOG2_HISTORY, var_threshold=MOG2_VAR_THRESHOLD):
        self.subtractor = cv2.createBackgroundSubtractorMOG2(
            history=history, varThreshold=var_threshold, detectShadows=False
        )

    def detect(self, frame):
        mask = self.subtractor.apply(frame)
        _, mask = cv2.threshold(mask, 128, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        detections = []
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            detections.append({'box': (x, y, w, h), 'area': w * h})
        return detections, mask
