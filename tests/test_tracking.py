from src.tracking.tracker import Tracker


def test_tracker_stable_id():
    tracker = Tracker()
    dets = [{'box': (50, 50, 5, 5)}]
    res1 = tracker.update(dets)
    tid = next(iter(res1.keys()))
    dets = [{'box': (52, 52, 5, 5)}]
    res2 = tracker.update(dets)
    assert tid in res2

def test_tracker_occlusion():
    tracker = Tracker(max_lost_frames=2)
    tracker.update([{'box': (50, 50, 5, 5)}])
    tracker.update([])
    res = tracker.update([{'box': (55, 55, 5, 5)}])
    assert len(res) == 1

def test_tracker_long_occlusion():
    tracker = Tracker(max_lost_frames=1)
    tracker.update([{'box': (50, 50, 5, 5)}])
    tracker.update([])
    tracker.update([])
    res = tracker.update([{'box': (60, 60, 5, 5)}])
    assert next(iter(res.keys())) != 0
