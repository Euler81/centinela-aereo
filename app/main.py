import sys
import tempfile
from pathlib import Path

import streamlit as st

# "streamlit run" solo agrega app/ al path: sumamos la raíz del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analysis.dashboard_data import (
    get_alerts,
    get_run_ids,
    get_tracks,
    get_trajectories,
)
from src.config import DB_PATH
from src.pipeline import Pipeline


def analyze(source, max_seconds=None):
    """Procesa un video o una cámara mostrando los cuadros anotados."""
    screen = st.empty()
    count = 0

    def on_frame(view, seconds):
        nonlocal count
        # Se dibuja uno de cada 3 cuadros para no frenar el análisis
        if count % 3 == 0:
            screen.image(view, channels='BGR')
        count += 1
        return max_seconds is None or seconds < max_seconds

    try:
        frames, _, run_id, tracks = Pipeline(source, DB_PATH).run(on_frame=on_frame)
    except (FileNotFoundError, ValueError) as error:
        st.error(f'No se pudo abrir la fuente: {error}')
        return

    alerts = get_alerts(DB_PATH, run_id)
    if not alerts.empty:
        alert_ids = sorted(alerts['track_id'].unique())
        st.error(f'¡Alerta! Se detectaron {len(alerts)} alertas (IDs: {", ".join(map(str, alert_ids))})')
    
    st.success(f'Listo: {frames} cuadros y {len(tracks)} tracks. Ver la pestaña Resultados.')


def show_results():
    run_ids = get_run_ids(DB_PATH)
    if not run_ids:
        st.warning('Todavía no hay ejecuciones. Analizá un video o usá la cámara.')
        return

    run_id = st.selectbox('Ejecución (la primera es la más reciente)', run_ids)
    tracks = get_tracks(DB_PATH, run_id)
    alerts = get_alerts(DB_PATH, run_id)
    if not alerts.empty:
        alert_ids = sorted(alerts['track_id'].unique())
        st.error(f'¡Alerta! Se detectaron {len(alerts)} alertas (IDs: {", ".join(map(str, alert_ids))})')
    st.metric('Tracks', len(tracks))
    if tracks.empty:
        st.info('Esta ejecución no tiene tracks suficientemente largos.')
        return
    st.dataframe(tracks, hide_index=True)
    st.download_button('Descargar tracks (CSV)', tracks.to_csv(index=False),
                       f'tracks_{run_id}.csv', 'text/csv')

    points = get_trajectories(DB_PATH, run_id)
    st.subheader('Trayectorias (coordenadas de la imagen, en píxeles)')
    st.vega_lite_chart(points, {
        'mark': {'type': 'line'},
        'encoding': {
            'x': {'field': 'x', 'type': 'quantitative'},
            'y': {'field': 'y', 'type': 'quantitative', 'scale': {'reverse': True, 'zero': False}},
            'color': {'field': 'track_id', 'type': 'nominal', 'title': 'Track'},
            'order': {'field': 'frame', 'type': 'quantitative'},
        },
    })

st.title('Centinela Aéreo')
st.caption('Detecta objetos en movimiento. Todavía no distingue drones, aves o aviones.')

video_tab, camera_tab, results_tab = st.tabs(['Video', 'Cámara en vivo', 'Resultados'])

with video_tab:
    upload = st.file_uploader('Video de cámara fija', type=['mp4', 'avi', 'mov', 'mkv'])
    if st.button('Analizar video', disabled=upload is None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ('video' + Path(upload.name).suffix)
            path.write_bytes(upload.getbuffer())
            analyze(str(path))

with camera_tab:
    st.write('Usa una cámara conectada a esta PC. Dejala fija; no se graba video.')
    index = st.number_input('Número de cámara', min_value=0, max_value=5, value=0)
    seconds = st.slider('Duración (segundos)', 10, 120, 30)
    if st.button('Iniciar cámara'):
        analyze(str(int(index)), max_seconds=seconds)

with results_tab:
    show_results()
