import argparse
import os
import sys
import time
import uuid

import cv2

from src.config import DB_PATH, MIN_TRACK_FRAMES, VIDEO_SOURCE, WARMUP_FRAMES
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
        track_durations = {}

        for frame in self.reader:
            if frames_count >= WARMUP_FRAMES:
                detections, _ = self.detector.detect(frame)
                tracked = self.tracker.update(detections)
                for tid, center in tracked.items():
                    all_detections.append({
                        'run_id': run_id, 'frame': frames_count, 't': self.reader.cap.get(0)/1000, 
                        'track_id': tid, 'x': center[0], 'y': center[1], 'w': 5.0, 'h': 5.0,
                        'class': 'no identificado', 'confidence': 1.0, 'source': 'pipeline'
                    })
                    track_durations[tid] = track_durations.get(tid, 0) + 1
            frames_count += 1
            if len(all_detections) >= 100:
                self.storage.save_detections(all_detections)
                all_detections = []
        
        if all_detections:
            self.storage.save_detections(all_detections)
        
        valid_tracks = {tid: dur for tid, dur in track_durations.items() if dur >= MIN_TRACK_FRAMES}
        for tid, dur in valid_tracks.items():
            self.storage.save_track({
                'run_id': run_id, 'track_id': tid, 't_start': 0, 't_end': dur,
                'class': 'no identificado', 'confidence': 1.0, 'direction_deg': 0, 'speed_px_s': 0, 'alert': 0
            })
            
        duration = time.time() - start_time
        return frames_count, duration, run_id, valid_tracks

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=VIDEO_SOURCE)
    args = parser.parse_args()
    
    pipeline = Pipeline(args.source)
    frames, duration, rid, valid_tracks = pipeline.run()
    
    print(f'Run ID: {rid}')
    print(f'FPS Video: {pipeline.reader.cap.get(cv2.CAP_PROP_FPS):.2f}')
    print(f'FPS procesamiento: {frames/duration:.2f}')
    print(f'Tracks: {len(valid_tracks)}')
    for tid, dur in valid_tracks.items():
        print(f'Track ID: {tid}, cuadros: {dur}')
    csv_path = f'data/output_{rid}.csv'
    Storage().export_csv(rid, csv_path)
    print(f'CSV exportado en: {csv_path}')
