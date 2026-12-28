# Arquitectura

Video -> movimiento -> detector -> seguimiento -> caracterización -> alertas -> SQLite -> Streamlit

## Módulos
1. Video: cuadros con marca de tiempo; reconexión en RTSP.
2. Movimiento: resta de fondo MOG2 (OpenCV) y máscara configurable de la escena.
3. Detector: YOLO ajustado a drone, bird, airplane. Inferencia sobre recortes de las zonas con movimiento y barrido completo periódico.
4. Seguimiento: ByteTrack. Probar con objetos diminutos, donde la asociación por solapamiento puede fallar; alternativa: distancia entre centros con filtro de Kalman.
5. Caracterización: clase por promedio de confianza a lo largo de la trayectoria.
6. Alertas: clase dron, confianza >= umbral, durante MIN_TRACK_FRAMES.

El modelo preentrenado en COCO no tiene la clase dron: hay que ajustarlo.
Línea base sin modelo propio: movimiento + seguimiento, todo como "no identificado".

## Tablas
detections: run_id, frame, t, track_id, x, y, w, h, class, confidence, source
tracks: run_id, track_id, t_start, t_end, class, confidence, direction_deg, speed_px_s, alert
runs: run_id, video, model, config, created_at

direction_deg es la dirección en la imagen (0 = derecha, antihorario), no un rumbo geográfico.

## Estimaciones opcionales (modelo pinhole)
    f_px = ancho_px / (2 * tan(HFOV/2))
    distancia = f_px * tamaño_real_supuesto / ancho_objeto_px
    elevación = inclinación_cámara + atan((cy - y) / f_px)
    altura = altura_cámara + distancia * sin(elevación)
Aproximación cerca del centro y sin distorsión. El error crece mucho con objetos de pocos píxeles.
