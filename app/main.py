import sys
from pathlib import Path

import streamlit as st

# "streamlit run" solo agrega app/ al path: sumamos la raíz del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analysis.dashboard_data import get_run_ids, get_tracks, get_trajectories
from src.config import DB_PATH

st.title('Centinela Aéreo')

run_ids = get_run_ids(DB_PATH)
if not run_ids:
    st.warning('No hay ejecuciones. Primero corré: python -m src.pipeline --source <video>')
    st.stop()

run_id = st.selectbox('Ejecución (la primera es la más reciente)', run_ids)
tracks = get_tracks(DB_PATH, run_id)
st.metric('Tracks', len(tracks))
if tracks.empty:
    st.info('Esta ejecución no tiene tracks suficientemente largos.')
    st.stop()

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
