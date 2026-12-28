import os
import subprocess
import sys

from tests.test_pipeline import make_video


def run_cli(source, tmp_path):
    env = os.environ.copy()
    env['DB_PATH'] = str(tmp_path / 'test.db')
    return subprocess.run([sys.executable, '-m', 'src.pipeline', '--source', str(source)],
                          env=env, capture_output=True, text=True, check=False)


def test_pipeline_cli_output(tmp_path):
    video = tmp_path / 'test.avi'
    make_video(video)

    result = run_cli(video, tmp_path)

    assert result.returncode == 0, result.stderr
    assert 'Cuadros procesados: 100' in result.stdout
    assert 'FPS del video: 30.00' in result.stdout
    assert 'Tracks: 1' in result.stdout
    assert list(tmp_path.glob('output_*.csv'))


def test_pipeline_cli_missing_video(tmp_path):
    result = run_cli(tmp_path / 'no_existe.avi', tmp_path)

    assert result.returncode == 1
    assert 'Error:' in result.stdout
