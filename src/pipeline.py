import argparse
import os
import sys
import time

from src.config import DB_PATH, VIDEO_SOURCE
from src.detection.motion import MotionDetector
from src.storage.manager import Storage
from src.tracking.tracker import Tracker
from src.video.reader import VideoReader


class Pipeline:
    def __init__(self, video_source=VIDEO_SOURCE):
        if not os.path.exists(video_source):
            print(f"Error: Video no encontrado en {video_source}")
            sys.exit(1)
        self.reader = VideoReader(video_source)
        self.detector = MotionDetector()
        self.tracker = Tracker()
        self.storage = Storage(DB_PATH)

    def run(self, run_id='default'):
        start_time = time.time()
        frames_count = 0
        for frame in self.reader:
            detections, _ = self.detector.detect(frame)
            tracked = self.tracker.update(detections)
            for tid, center in tracked.items():
                data = {
                    'run_id': run_id, 'frame': frames_count, 't': time.time() - start_time,
                    'track_id': tid, 'x': center[0], 'y': center[1], 'w': 0, 'h': 0,
                    'class': 'no identificado', 'confidence': 1.0, 'source': 'pipeline'
                }
                self.storage.save_detection(data)
            frames_count += 1
        
        duration = time.time() - start_time
        return frames_count, duration

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=VIDEO_SOURCE)
    args = parser.parse_args()
    
    pipeline = Pipeline(args.source)
    frames, duration = pipeline.run()
    
    print(f"Cuadros procesados: {frames}")
    print(f"FPS de procesamiento: {frames/duration:.2f}")
    print(f"Ruta DB: {DB_PATH}")

