"""Descarga el modelo de clasificacion a models/aereo.pt y verifica su integridad."""
import hashlib
import urllib.request
from pathlib import Path

URL = ('https://github.com/JeyaVardhan-L/Train_YOLO_Customdataset/raw/'
       'c926691cf1a5ef4854d4b44e29cb3196fc84cbb4/weights/best.pt')
SHA256 = '22eea7251a0c8db2e0d0aa2436e45095e1943083bfbf022afd60feee556b20bf'


def main(target='models/aereo.pt'):
    data = urllib.request.urlopen(URL).read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit('El archivo descargado no coincide: no se guarda.')
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    Path(target).write_bytes(data)
    print(f'Modelo guardado en {target}')


if __name__ == '__main__':
    main()
