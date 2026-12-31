from pathlib import Path

import cv2
from streamlit.testing.v1 import AppTest

from src import config
from src.analysis.dashboard_data import get_run_ids, get_tracks, get_trajectories
from src.pipeline import Pipeline
from tests.test_live import FakeCamera
from tests.test_pipeline import make_video

APP = str(Path(__file__).resolve().parents[1] / 'app' / 'main.py')


def run_pipeline(tmp_path):
    video = tmp_path / 'test.avi'
    database = str(tmp_path / 'test.db')
    make_video(video)
    run_id = Pipeline(str(video), database).run()[2]
    return database, run_id


def test_dashboard_data(tmp_path):
    database, run_id = run_pipeline(tmp_path)

    assert get_run_ids(database) == [run_id]
    assert len(get_tracks(database, run_id)) == 1
    assert len(get_trajectories(database, run_id)) >= 55


def test_dashboard_shows_run(tmp_path, monkeypatch):
    database, run_id = run_pipeline(tmp_path)
    monkeypatch.setattr(config, 'DB_PATH', database)

    app = AppTest.from_file(APP, default_timeout=30).run()

    assert not app.exception
    assert app.selectbox[0].value == run_id
    assert app.metric[0].value == '1'


def test_dashboard_without_data(tmp_path, monkeypatch):
    monkeypatch.setattr(config, 'DB_PATH', str(tmp_path / 'vacia.db'))

    app = AppTest.from_file(APP, default_timeout=30).run()

    assert not app.exception
    assert app.warning


def test_dashboard_camera_button(tmp_path, monkeypatch):
    database = str(tmp_path / 'camara.db')
    monkeypatch.setattr(config, 'DB_PATH', database)
    monkeypatch.setattr(cv2, 'VideoCapture', FakeCamera)

    app = AppTest.from_file(APP, default_timeout=30).run()
    next(b for b in app.button if b.label == 'Iniciar cámara').click().run()

    assert not app.exception
    assert app.success
    assert app.metric[0].value == '1'
    assert len(get_run_ids(database)) == 1


def test_dashboard_alert_notice(tmp_path, monkeypatch):
    database, run_id = run_pipeline(tmp_path)
    monkeypatch.setattr(config, 'DB_PATH', database)

    # Sin alerta: no se muestra st.error
    app_no_alert = AppTest.from_file(APP, default_timeout=30).run()
    assert not app_no_alert.error

    # Con alerta: se muestra st.error
    from src.storage.manager import Storage
    storage = Storage(database)
    storage.save_alert({'run_id': run_id, 'track_id': 0, 'frame': 10, 'class': 'dron', 'alert_time': 1.0})

    app_alert = AppTest.from_file(APP, default_timeout=30).run()
    assert app_alert.error
    assert '1' in app_alert.error[0].value
    assert '0' in app_alert.error[0].value

