import os

import pandas as pd

from src.storage.manager import Storage


def test_storage_and_export(tmp_path):
    db_file = tmp_path / 'test.db'
    storage = Storage(db_path=str(db_file))
    
    data = {
        'run_id': 'test_run', 'frame': 1, 't': 0.1, 'track_id': 1,
        'x': 10.0, 'y': 10.0, 'w': 5.0, 'h': 5.0, 'class': 'drone',
        'confidence': 0.9, 'source': 'test'
    }
    storage.save_detection(data)
    
    csv_file = tmp_path / 'export.csv'
    storage.export_csv('test_run', str(csv_file))
    
    assert os.path.exists(csv_file)
    df = pd.read_csv(csv_file)
    assert len(df) == 1
    assert df['run_id'].iloc[0] == 'test_run'
