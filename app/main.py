import sys
import tempfile
from pathlib import Path

import cv2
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

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500\
&family=Barlow+Condensed:wght@600;700&display=swap');
.stApp {font-family: Barlow, sans-serif;
  background: linear-gradient(#22d3f50a 1px, transparent 1px) 0 0/100% 40px,
              linear-gradient(90deg, #22d3f50a 1px, transparent 1px) 0 0/40px 100%, #06111F;}
.block-container {max-width: 1180px; padding-top: 2rem;}
.hero {position: relative; padding: 1.4rem 1.8rem; margin-bottom: 1rem;}
.hero::before, .hero::after {content: ""; position: absolute; width: 34px; height: 34px;
  border: 2px solid #22D3F5;}
.hero::before {top: 0; left: 0; border-width: 2px 0 0 2px;}
.hero::after {bottom: 0; right: 0; border-width: 0 2px 2px 0;}
.hero h1 {font: 700 clamp(2.6rem, 6vw, 4.6rem)/1 'Barlow Condensed', sans-serif;
  text-transform: uppercase; margin: 0; padding: 0; color: #fff;}
.hero p {margin: .4rem 0 0; color: #9DB9CC; font-size: 1.05rem;}
h3 {font-family: 'Barlow Condensed', sans-serif !important;}
[data-testid="stMetric"] {background: #0C1F35cc; border-left: 3px solid #22D3F5;
  padding: .8rem 1rem;}
[data-testid="stMetricValue"] {font: 700 2.6rem 'Barlow Condensed', sans-serif; color: #22D3F5;}
</style>
"""


X = {'field': 'x', 'type': 'quantitative', 'title': 'x'}
Y = {'field': 'y', 'type': 'quantitative', 'title': 'y', 'scale': {'reverse': True}}
COLOR = {'field': 'track_id', 'type': 'nominal', 'title': 'ID',
         'scale': {'range': ['#22D3F5', '#FFC857', '#7CF29C', '#FF7AA2', '#B69CFF']}}
CHART = {
    'height': 440,
    'background': '#081828',
    'config': {
        'axis': {'gridColor': '#16344F', 'labelColor': '#9DB9CC', 'titleColor': '#9DB9CC'},
        'legend': {'labelColor': '#E8F3FA', 'titleColor': '#E8F3FA'},
        'view': {'stroke': '#1D4462'},
    },
    'encoding': {'x': X, 'y': Y, 'color': COLOR},
    'layer': [
        {'mark': {'type': 'line', 'strokeWidth': 3},
         'encoding': {'order': {'field': 'frame', 'type': 'quantitative'}}},
        {'transform': [{'window': [{'op': 'row_number', 'as': 'n'}], 'groupby': ['track_id'],
                        'sort': [{'field': 'frame', 'order': 'descending'}]},
                       {'filter': 'datum.n === 1'}],
         'mark': {'type': 'point', 'size': 260, 'strokeWidth': 3}},
    ],
}


def analyze(source, max_seconds=None):
    """Procesa un video o una cámara mostrando los cuadros anotados."""
    # El total de cuadros solo se conoce en los videos, no en la cámara
    total = 0
    if max_seconds is None:
        video = cv2.VideoCapture(str(source))
        total = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        video.release()
    bar = st.progress(0.0, text='Preparando el análisis…')
    screen = st.empty()
    count = 0

    def on_frame(view, seconds):
        nonlocal count
        # Se dibuja uno de cada 3 cuadros para no frenar el análisis
        if count % 3 == 0:
            screen.image(view, channels='BGR')
        count += 1
        if total > 0:
            done = min(count / total, 1.0)
            bar.progress(done, text=f'Analizando: {done:.0%} ({count} de {total} cuadros)')
        elif max_seconds:
            done = min(seconds / max_seconds, 1.0)
            bar.progress(done, text=f'Cámara: {seconds:.0f} de {max_seconds} s')
        return max_seconds is None or seconds < max_seconds

    try:
        frames, _, run_id, tracks = Pipeline(source, DB_PATH).run(on_frame=on_frame)
    except (FileNotFoundError, ValueError) as error:
        bar.empty()
        st.error(f'No se pudo abrir la fuente: {error}')
        return

    bar.progress(1.0, text='Análisis completo')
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
    total, longest, fastest, warned = st.columns(4)
    total.metric('Objetos seguidos', len(tracks))
    longest.metric('Mayor permanencia', f"{tracks['duration_s'].max() if len(tracks) else 0:.1f} s")
    fastest.metric('Velocidad máxima', f"{tracks['speed_px_s'].max() if len(tracks) else 0:.0f} px/s")
    warned.metric('Alertas', len(alerts))
    if tracks.empty:
        st.info('Esta ejecución no tiene tracks suficientemente largos.')
        return

    st.subheader('Mapa de trayectorias')
    st.vega_lite_chart(get_trajectories(DB_PATH, run_id), CHART, theme=None)
    st.caption('Posición en la imagen, en píxeles. El círculo marca el último punto de cada objeto.')

    st.subheader('Objetos')
    st.dataframe(tracks, hide_index=True, column_config={
        'track_id': 'ID',
        't_start': st.column_config.NumberColumn('Inicio (s)', format='%.1f'),
        't_end': st.column_config.NumberColumn('Fin (s)', format='%.1f'),
        'duration_s': st.column_config.NumberColumn('Duración (s)', format='%.1f'),
        'class': 'Clase',
        'direction_deg': st.column_config.NumberColumn('Dirección (°)', format='%.0f'),
        'speed_px_s': st.column_config.NumberColumn('Velocidad (px/s)', format='%.0f'),
        'alert': st.column_config.CheckboxColumn('Alerta'),
    })
    st.download_button('Descargar tracks (CSV)', tracks.to_csv(index=False),
                       f'tracks_{run_id}.csv', 'text/csv')


st.set_page_config(page_title='Centinela Aéreo', page_icon='📡', layout='wide')
st.markdown(STYLE, unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>Centinela Aéreo</h1>'
            '<p>Detección y seguimiento de objetos en movimiento. '
            'Clasificación experimental: dron, ave o avión.</p></div>', unsafe_allow_html=True)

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
