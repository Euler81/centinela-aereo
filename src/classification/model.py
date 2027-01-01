"""Clasifica un objeto en movimiento como dron, ave o avion con un modelo YOLO."""
from pathlib import Path

from src.config import CONF_THRESHOLD, DEVICE, MODEL_PATH

UNKNOWN = 'no identificado'
NAMES = {'drone': 'dron', 'bird': 'ave', 'aircrafts': 'avion'}


class Classifier:
    def __init__(self, path=MODEL_PATH):
        self.model = None
        path = path or 'models/aereo.pt'
        if Path(path).is_file():
            from ultralytics import YOLO

            self.model = YOLO(path)

    def classify(self, box, frame):
        """Devuelve (clase, confianza) para la caja (x, y, ancho, alto) del cuadro."""
        if self.model is None:
            return UNKNOWN, 0.0
        x, y, w, h = box
        cx, cy = x + w / 2, y + h / 2
        # Recorte alrededor del objeto para que no se pierda al reducir la imagen
        half = max(4 * max(w, h), 160)
        left, top = max(int(cx - half), 0), max(int(cy - half), 0)
        crop = frame[top:int(cy + half), left:int(cx + half)]
        result = self.model.predict(crop, imgsz=320, conf=CONF_THRESHOLD,
                                    device=DEVICE, verbose=False)[0]
        best = UNKNOWN, 0.0
        for found in result.boxes:
            x1, y1, x2, y2 = found.xyxy[0].tolist()
            name = NAMES.get(result.names[int(found.cls)].lower())
            conf = float(found.conf)
            covers = x1 <= cx - left <= x2 and y1 <= cy - top <= y2
            if name and covers and conf > best[1]:
                best = name, conf
        return best
