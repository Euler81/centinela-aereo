import os

import cv2


class VideoReader:
    def __init__(self, source):
        if not os.path.exists(source) and not (isinstance(source, str) and source.isdigit()):
            raise FileNotFoundError(f"Archivo de video no encontrado: {source}")
        
        # Un número ("0", "1") es una cámara: OpenCV lo necesita como entero
        self.live = isinstance(source, str) and source.isdigit()
        self.cap = cv2.VideoCapture(int(source) if self.live else source)
        if not self.cap.isOpened():
            raise ValueError(f"No se pudo abrir el video: {source}")
            
    def __iter__(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            yield frame
            
    def close(self):
        self.cap.release()
