import argparse
import math
import os
import sys
import time
import uuid
from collections import Counter

import cv2

from src.analysis.alerts import AlertManager
from src.config import (
    CLASSIFY_EVERY,
    DB_PATH,
    MIN_TRACK_FRAMES,
    VIDEO_SOURCE,
    WARMUP_FRAMES,
)
from src.detection.motion import MotionDetector

try:
    from src.classification.model import Classifier
    HAS_CLASSIFIER = True
except ImportError:
    HAS_CLASSIFIER = False
from src.storage.manager import Storage
from src.tracking.tracker import Tracker
from src.video.reader import VideoReader

UNKNOWN = 'no identificado'


def _majority(votes):
    """Clase mas repetida; "no identificado" si se reconocio en menos del 30 % de las veces."""
    known = [(name, conf) for name, conf in votes if name != UNKNOWN]
    if not known or len(known) < 0.3 * len(votes):
        return UNKNOWN, None
    name = Counter(n for n, _ in known).most_common(1)[0][0]
    scores = [c for n, c in known if n == name]
    return name, sum(scores) / len(scores)


class Pipeline:
    def __init__(self, video_source=VIDEO_SOURCE, db_path=DB_PATH):
        self.reader = VideoReader(video_source)
        self.fps = self.reader.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.detector = MotionDetector()
        self.tracker = Tracker()
        self.classifier = Classifier() if HAS_CLASSIFIER else None
        os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)
        self.storage = Storage(db_path)
        self.alert_manager = AlertManager(self.storage)

    def run(self, run_id=None, show=False, on_frame=None):
        run_id = run_id or uuid.uuid4().hex[:8]
        start = time.time()
        frames = 0
        pending = []
        history = {}
        self.labels = {}
        votes = {}
        live = self.reader.live
        frames_iter = iter(self.reader)

        while True:
            # Ctrl+C corta la captura y conserva lo registrado
            try:
                frame = next(frames_iter, None)
            except KeyboardInterrupt:
                break
            if frame is None:
                break
            # En cámara se usa el reloj; en archivo, el tiempo del video
            now = time.time() - start if live else frames / self.fps
            # El detector aprende el fondo en todos los cuadros, incluido el calentamiento
            detections, _ = self.detector.detect(frame)
            if frames >= WARMUP_FRAMES:
                tracker_ids = self.tracker.update(detections)
                for tid in tracker_ids:
                    # Clasificación
                    # El modelo es lento en CPU: se repite cada CLASSIFY_EVERY cuadros
                    cached = self.labels.get(tid)
                    if not self.classifier or len(history.get(tid, [])) < 5:
                        cls_name, conf = UNKNOWN, 0.0
                    elif cached is None or frames - cached[2] >= CLASSIFY_EVERY:
                        box = self.tracker.tracks[tid]['box']
                        cls_name, conf = self.classifier.classify(box, frame)
                        votes.setdefault(tid, []).append((cls_name, conf))
                        # Se decide con las ultimas 5 lecturas para evitar parpadeos
                        recent = votes[tid][-5:]
                        if sum(name != UNKNOWN for name, _ in recent) >= 2:
                            cls_name, conf = _majority(recent)
                        else:
                            cls_name, conf = UNKNOWN, 0.0
                        self.labels[tid] = cls_name, conf, frames
                    else:
                        cls_name, conf = cached[:2]

                    self.alert_manager.process_detection(run_id, frames, tid, cls_name, conf)
                    x, y, w, h = self.tracker.tracks[tid]['box']
                    t = now
                    cx, cy = x + w / 2, y + h / 2
                    history.setdefault(tid, []).append((t, cx, cy))
                    pending.append({
                        'run_id': run_id, 'frame': frames, 't': t, 'track_id': tid,
                        'x': cx, 'y': cy, 'w': w, 'h': h,
                        'class': cls_name, 'confidence': conf, 'source': 'movimiento',
                    })
            frames += 1
            if show and not self._show(frame, history):
                break
            # on_frame recibe el cuadro anotado; si devuelve False, se detiene
            if on_frame and on_frame(self._annotate(frame, history), now) is False:
                break
            if len(pending) >= 100:
                self.storage.save_detections(pending)
                pending = []

        if pending:
            self.storage.save_detections(pending)
        self.reader.close()

        tracks = []
        for tid, points in history.items():
            if len(points) < MIN_TRACK_FRAMES:
                continue
            (t0, x0, y0), (t1, x1, y1) = points[0], points[-1]
            dx, dy = x1 - x0, y1 - y0
            seconds = t1 - t0
            # Dirección en la imagen: 0 = derecha, antihorario
            direction = math.degrees(math.atan2(-dy, dx)) % 360 if (dx or dy) else None
            is_alert = 1 if self.storage.get_alert_for_track(run_id, tid) else 0
            speed = math.hypot(dx, dy) / seconds if seconds else None
            label, score = _majority(votes.get(tid, []))
            self.storage.save_track({
                'run_id': run_id, 'track_id': tid, 't_start': t0, 't_end': t1,
                'class': label, 'confidence': score,
                'direction_deg': direction, 'speed_px_s': speed, 'alert': is_alert,
            })
            duration = seconds if live else len(points) / self.fps
            tracks.append({'id': tid, 'frames': len(points), 'seconds': duration})

        tracks.sort(key=lambda item: item['frames'], reverse=True)
        if show:
            cv2.destroyAllWindows()
        return frames, time.time() - start, run_id, tracks

    def _show(self, frame, history):
        """Ventana de OpenCV. Devuelve False si se pide salir (q o Esc)."""
        cv2.imshow('Centinela Aereo - q para salir', self._annotate(frame, history))
        return cv2.waitKey(1) & 0xFF not in (ord('q'), 27)

    def _annotate(self, frame, history):
        """Copia del cuadro con los tracks confirmados marcados."""
        view = frame.copy()
        for tid, track in self.tracker.tracks.items():
            if track['lost_frames'] or len(history.get(tid, [])) < MIN_TRACK_FRAMES:
                continue
            x, y, w, h = track['box']
            cv2.rectangle(view, (x - 6, y - 6), (x + w + 6, y + h + 6), (0, 255, 255), 2)
            cv2.putText(view, f'ID {tid} {self.labels.get(tid, (UNKNOWN,))[0]}', (x - 6, max(y - 12, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        return view


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=VIDEO_SOURCE, help='archivo o número de cámara')
    parser.add_argument('--show', action='store_true', help='ver la detección en vivo')
    args = parser.parse_args()

    try:
        pipeline = Pipeline(args.source)
    except (FileNotFoundError, ValueError) as error:
        print(f'Error: {error}')
        sys.exit(1)

    frames, duration, run_id, tracks = pipeline.run(show=args.show)
    csv_path = os.path.join(os.path.dirname(DB_PATH), f'output_{run_id}.csv')
    pipeline.storage.export_csv(run_id, csv_path)

    print(f'Run ID: {run_id}')
    print(f'Cuadros procesados: {frames}')
    if not pipeline.reader.live:
        print(f'FPS del video: {pipeline.fps:.2f}')
    print(f'FPS de procesamiento: {frames / duration:.2f}')
    print(f'Tracks: {len(tracks)}')
    for track in tracks[:5]:
        print(f"  ID {track['id']}: {track['frames']} cuadros, {track['seconds']:.1f} s")
    print(f'Base de datos: {DB_PATH}')
    print(f'CSV: {csv_path}')


if __name__ == '__main__':
    main()
