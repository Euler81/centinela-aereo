import argparse
import os
import sys
import time
import uuid

from src.config import DB_PATH, VIDEO_SOURCE, WARMUP_FRAMES
from src.detection.motion import MotionDetector
from src.storage.manager import Storage
from src.tracking.tracker import Tracker
from src.video.reader import VideoReader


class Pipeline:
    def __init__(self, video_source=VIDEO_SOURCE):
        if not os.path.exists(video_source):
            print(f'Error: Video no encontrado en {video_source}')
            sys.exit(1)
        self.reader = VideoReader(video_source)
        self.detector = MotionDetector()
        self.tracker = Tracker()
        self.storage = Storage(DB_PATH)

    def run(self, run_id=None):
        run_id = run_id or str(uuid.uuid4())[:8]
        start_time = time.time()
        frames_count = 0
        all_detections = []
        
        for frame in self.reader:
            if frames_count < WARMUP_FRAMES:
                self.detector.detect(frame)
            else:
                detections, _ = self.detector.detect(frame)
                tracked = self.tracker.update(detections)
                for tid, center in tracked.items():
                    all_detections.append({
                        'run_id': run_id, 'frame': frames_count, 't': self.reader.cap.get(0)/1000, 
                        'track_id': tid, 'x': center[0], 'y': center[1], 'w': 0, 'h': 0,
                        'class': 'no identificado', 'confidence': 1.0, 'source': 'pipeline'
                    })
            frames_count += 1
            if len(all_detections) >= 100:
                self.storage.save_detections(all_detections)
                all_detections = []
        
        if all_detections:
            self.storage.save_detections(all_detections)
        duration = time.time() - start_time
        return frames_count, duration, run_id

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=VIDEO_SOURCE)
    args = parser.parse_args()
    
    pipeline = Pipeline(args.source)
    frames, duration, rid = pipeline.run()
    
    print(f'Run ID: {rid}')
    print(f'Cuadros procesados: {frames}')
    print(f'FPS procesamiento: {frames/duration:.2f}')
    print(f'Ruta DB: {DB_PATH}')
    csv_path = f'data/output_{rid}.csv'
    Storage().export_csv(rid, csv_path)
    print(f'CSV exportado en: {csv_path}')
