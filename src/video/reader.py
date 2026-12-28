import os

import cv2


class VideoReader:
    def __init__(self, source):
        if not os.path.exists(source) and not (isinstance(source, str) and source.isdigit()):
            raise FileNotFoundError(f"Archivo de video no encontrado: {source}")
        
        self.cap = cv2.VideoCapture(source)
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
