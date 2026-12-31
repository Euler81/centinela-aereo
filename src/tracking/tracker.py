import numpy as np


class Tracker:
    def __init__(self, max_distance=50, max_lost_frames=5):
        self.max_distance = max_distance
        self.max_lost_frames = max_lost_frames
        self.tracks = {}
        self.next_id = 0

    def update(self, detections):
        new_tracks = {}
        centers = [((d['box'][0] + d['box'][2]/2), (d['box'][1] + d['box'][3]/2)) for d in detections]
        assigned_tracks = set()
        for i, center in enumerate(centers):
            box = detections[i]['box']
            best_track_id = None
            min_dist = self.max_distance
            for tid, t in self.tracks.items():
                if tid in assigned_tracks:
                    continue
                pred_center = (t['center'][0] + t['velocity'][0], t['center'][1] + t['velocity'][1])
                dist = np.linalg.norm(np.array(center) - np.array(pred_center))
                if dist < min_dist:
                    min_dist = dist
                    best_track_id = tid
            if best_track_id is not None:
                t = self.tracks[best_track_id]
                new_velocity = (center[0] - t['center'][0], center[1] - t['center'][1])
                new_tracks[best_track_id] = {'center': center, 'lost_frames': 0, 'velocity': new_velocity, 'box': box}
                assigned_tracks.add(best_track_id)
            else:
                new_tracks[self.next_id] = {'center': center, 'lost_frames': 0, 'velocity': (0, 0), 'box': box}
                self.next_id += 1
        for tid, t in self.tracks.items():
            if tid not in assigned_tracks and t['lost_frames'] < self.max_lost_frames:
                new_tracks[tid] = {'center': (t['center'][0] + t['velocity'][0], t['center'][1] + t['velocity'][1]), 
                                   'lost_frames': t['lost_frames'] + 1, 'velocity': t['velocity'], 'box': t['box']}
        self.tracks = new_tracks
        return {tid: t['center'] for tid, t in self.tracks.items() if t['lost_frames'] == 0}
