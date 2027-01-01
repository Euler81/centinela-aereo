import numpy as np

from src.classification.model import UNKNOWN, Classifier
from src.pipeline import _majority


def test_without_model_file_everything_is_unknown(tmp_path):
    classifier = Classifier(str(tmp_path / 'no_existe.pt'))

    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    assert classifier.classify((10, 10, 5, 5), frame) == (UNKNOWN, 0.0)


def test_track_class_needs_enough_recognitions():
    assert _majority([('dron', 0.8), ('dron', 0.6), (UNKNOWN, 0.0)])[0] == 'dron'
    assert _majority([('dron', 0.9)] + [(UNKNOWN, 0.0)] * 9) == (UNKNOWN, None)
