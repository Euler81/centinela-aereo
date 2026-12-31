import time

from src.config import ALERT_CONF, ALERT_MIN_FRAMES
from src.storage.manager import Storage


class AlertManager:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.tracked_frames = {}  # {track_id: count}
        self.alerted_tracks = set()

    def process_detection(self, run_id, frame, track_id, cls, conf):
        # Reiniciar contador SOLO si la clase cambia o no es dron
        if cls != "dron" or conf < ALERT_CONF:
            self.tracked_frames[track_id] = 0
            return False

        # Incrementar contador
        count = self.tracked_frames.get(track_id, 0) + 1
        self.tracked_frames[track_id] = count

        # Alertar si alcanza el mínimo configurado
        if count >= ALERT_MIN_FRAMES and track_id not in self.alerted_tracks:
            # Guardar en base de datos
            self.storage.save_alert(
                {
                    "run_id": run_id,
                    "track_id": track_id,
                    "frame": frame,
                    "class": cls,
                    "alert_time": time.time(),
                }
            )
            self.alerted_tracks.add(track_id)
            return True
        return False
