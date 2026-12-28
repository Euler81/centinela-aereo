import matplotlib.pyplot as plt
import streamlit as st

from app.data_logic.dashboard_data import get_detections, get_run_ids, get_tracks
from src.config import DB_PATH

st.title('Tablero de Detección Aérea')

run_ids = get_run_ids(DB_PATH)
if len(run_ids) == 0:
    st.warning('No hay ejecuciones registradas.')
else:
    run_id = st.selectbox('Seleccionar ejecución', run_ids)
    if run_id:
        tracks = get_tracks(DB_PATH, run_id)
        st.dataframe(tracks)
        
        csv = tracks.to_csv(index=False)
        st.download_button('Descargar CSV', csv, f'tracks_{run_id}.csv', 'text/csv')
        
        fig, ax = plt.subplots()
        for tid in tracks['track_id']:
            dets = get_detections(DB_PATH, run_id, tid)
            ax.plot(dets['x'], dets['y'], label=f'Track {tid}')
        ax.invert_yaxis()
        st.pyplot(fig)
