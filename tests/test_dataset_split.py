import pytest

from scripts.split_dataset import split_dataset


def make(folder, name, content):
    (folder / name).write_bytes(content)


def test_assignment_is_stable_and_copies_stay_together(tmp_path):
    out = tmp_path / 'splits.csv'
    for i in range(20):
        make(tmp_path, f'v{i}.mp4', f'video {i}'.encode())
    before = split_dataset(tmp_path, out)

    make(tmp_path, 'copia.mp4', b'video 0')
    make(tmp_path, 'nuevo.mp4', b'otro video')
    after = split_dataset(tmp_path, out)

    assert all(after[name] == group for name, group in before.items())
    assert after['copia.mp4'] == after['v0.mp4']
    assert set(after.values()) <= {'train', 'val', 'test'}


def test_synthetic_and_empty_folder_are_rejected(tmp_path):
    make(tmp_path, 'sintetico_prueba.mp4', b'x')
    with pytest.raises(ValueError):
        split_dataset(tmp_path, tmp_path / 'splits.csv')
