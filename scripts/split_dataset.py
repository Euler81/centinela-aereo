"""Asigna cada video de data/raw a train, val o test segun su contenido."""
import csv
import hashlib
from pathlib import Path

EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv'}


def group_for(path):
    with open(path, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    bucket = int(digest, 16) % 10
    if bucket < 6:
        return 'train'
    return 'val' if bucket < 8 else 'test'


def split_dataset(source_dir='data/raw', output='docs/splits.csv'):
    videos = sorted(
        p for p in Path(source_dir).rglob('*')
        if p.suffix.lower() in EXTENSIONS and not p.name.startswith('sintetico')
    )
    if not videos:
        raise ValueError(f'No hay videos reales en {source_dir}')
    result = {p.relative_to(source_dir).as_posix(): group_for(p) for p in videos}
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['video', 'grupo'])
        writer.writerows(result.items())
    return result


if __name__ == '__main__':
    groups = list(split_dataset().values())
    for name in ('train', 'val', 'test'):
        print(name, groups.count(name))
