from src.config import ALERT_MIN_FRAMES
from src.pipeline import Pipeline
from src.storage.manager import Storage


class FakeDetector:
    def detect(self, frame):
        return [{"box": [10, 10, 50, 50]}], None


class FakeClassifier:
    def __init__(self, cls_name="dron", confidence=0.9):
        self.cls_name = cls_name
        self.confidence = confidence

    def classify(self, box, frame):
        return self.cls_name, self.confidence


def test_pipeline_alert_generation():
    pipeline = Pipeline(video_source="data/sample/demo.mp4", db_path=":memory:")
    pipeline.detector = FakeDetector()
    pipeline.classifier = FakeClassifier("dron", 0.9)
    
    # Ejecutar pipeline reducido
    _, _, run_id, tracks = pipeline.run()
    
    # Verificar que al menos un track tiene alerta activa
    assert len(tracks) > 0
    # Consultar alertas en la base de datos (tabla alerts)
    cursor = pipeline.storage.conn.execute('SELECT count(*) FROM alerts WHERE run_id = ?', (run_id,))
    count = cursor.fetchone()[0]
    assert count > 0, "Debería haber al menos una entrada en la tabla alerts"


def test_pipeline_low_confidence_no_alert():
    pipeline = Pipeline(video_source="data/sample/demo.mp4", db_path=":memory:")
    pipeline.detector = FakeDetector()
    pipeline.classifier = FakeClassifier("dron", 0.3)

    _, _, run_id, tracks = pipeline.run()

    assert len(tracks) > 0
    cursor = pipeline.storage.conn.execute('SELECT count(*) FROM alerts WHERE run_id = ?', (run_id,))
    count = cursor.fetchone()[0]
    assert count == 0, "Un clasificador falso con confianza baja no debe generar alerta"


def test_alert_interruption():
    # Prueba de reinicio del contador si hay huecos
    from src.analysis.alerts import AlertManager
    storage = Storage(":memory:")
    manager = AlertManager(storage)
    run_id = "test_run"
    track_id = 10
    
    # N-1 cuadros como dron
    for i in range(ALERT_MIN_FRAMES - 1):
        assert not manager.process_detection(run_id, i, track_id, "dron", 0.9)
    
    # Hueco: pasar clase diferente ("ave")
    manager.process_detection(run_id, 100, track_id, "ave", 0.9)
    
    # Probar que después del hueco no alerta inmediatamente
    # (El contador se reinicia a 0)
    assert not manager.process_detection(run_id, 101, track_id, "dron", 0.9)
    
    # Completar el nuevo ciclo N cuadros
    alerted = False
    for i in range(ALERT_MIN_FRAMES):
        # Asegurar que el contador realmente avance en cada llamada
        # En la primera iteración después del reinicio, count será 1
        # En la i-ésima, count será i+1
        # Necesitamos ALERT_MIN_FRAMES cuadros consecutivos
        res = manager.process_detection(run_id, 200 + i, track_id, "dron", 0.9)
        if res:
            alerted = True
    
    # Después de ALERT_MIN_FRAMES intentos, el último debería haber devuelto True
    assert alerted, "Debería haber disparado la alerta tras N cuadros consecutivos"
