from src import config


def test_config_values():
    assert config.VIDEO_SOURCE == "data/sample/demo.mp4"
    assert config.MODEL_PATH is None
    assert config.DEVICE == "cpu"
    assert config.CONF_THRESHOLD == 0.25
    assert config.ALERT_CONF == 0.6
    assert config.MIN_TRACK_FRAMES == 10
    assert config.TILE_SIZE == 640
    assert config.DB_PATH == "data/events.db"
    assert config.CAMERA_HFOV_DEG is None
