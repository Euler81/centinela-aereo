import os
import runpy

import dotenv

from src import config


def test_config_defaults(monkeypatch):
    """Comprueba los valores por defecto sin depender del .env local."""
    monkeypatch.setattr(dotenv, 'load_dotenv', lambda *args, **kwargs: False)
    monkeypatch.setattr(os, 'environ', {})

    values = runpy.run_path(config.__file__)

    assert values['VIDEO_SOURCE'] == 'data/sample/demo.mp4'
    assert values['MODEL_PATH'] is None
    assert values['DEVICE'] == 'cpu'
    assert values['CONF_THRESHOLD'] == 0.25
    assert values['ALERT_CONF'] == 0.6
    assert values['MIN_TRACK_FRAMES'] == 10
    assert values['TILE_SIZE'] == 640
    assert values['DB_PATH'] == 'data/events.db'
    assert values['CAMERA_HFOV_DEG'] is None
