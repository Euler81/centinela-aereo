import os

from src.pipeline import Pipeline


def test_demo_file_tracks(tmp_path):
    """Confirma que data/sample/demo.mp4 genera al menos un track."""
    video = 'data/sample/demo.mp4'
    assert os.path.exists(video)

    *_, tracks = Pipeline(video, str(tmp_path / 'demo.db')).run()

    assert len(tracks) >= 1
