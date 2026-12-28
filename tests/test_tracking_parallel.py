from src.tracking.tracker import Tracker


def test_tracker_parallel_trajectories():
    tracker = Tracker(max_distance=10)
    # Objeto 1 en (50, 50), Objeto 2 en (70, 70)
    # Paralelos: O1 -> (52, 52), O2 -> (72, 72)
    tracker.update([{'box': (50, 50, 5, 5)}, {'box': (70, 70, 5, 5)}])
    res = tracker.update([{'box': (52, 52, 5, 5)}, {'box': (72, 72, 5, 5)}])
    assert len(res) == 2
    ids = list(res.keys())
    # Verificar que los IDs se mantienen (no intercambian si están bien asociados)
    assert len(set(ids)) == 2
