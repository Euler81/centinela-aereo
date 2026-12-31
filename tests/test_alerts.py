from src.analysis.alerts import AlertManager
from src.config import MIN_TRACK_FRAMES
from src.storage.manager import Storage


def test_alert_logic():
    storage = Storage(":memory:")
    manager = AlertManager(storage)
    run_id = "test_run"
    track_id = 1
    
    # Simular detecciones insuficientes
    for i in range(MIN_TRACK_FRAMES - 1):
        alerted = manager.process_detection(run_id, i, track_id, "dron", 0.9)
        assert not alerted
    
    # Simular detección número N
    alerted = manager.process_detection(run_id, MIN_TRACK_FRAMES, track_id, "dron", 0.9)
    assert alerted
    
    # Verificar no repetición
    alerted_again = manager.process_detection(run_id, MIN_TRACK_FRAMES + 1, track_id, "dron", 0.9)
    assert not alerted_again

def test_no_alert_on_non_drone():
    storage = Storage(":memory:")
    manager = AlertManager(storage)
    run_id = "test_run"
    track_id = 2
    
    for i in range(MIN_TRACK_FRAMES + 1):
        alerted = manager.process_detection(run_id, i, track_id, "ave", 0.9)
        assert not alerted

def test_interruption():
    storage = Storage(":memory:")
    manager = AlertManager(storage)
    run_id = "test_run"
    track_id = 3
    
    # Dron durante N/2
    for i in range(MIN_TRACK_FRAMES // 2):
        manager.process_detection(run_id, i, track_id, "dron", 0.9)
        
    # Interrupción con "no identificado"
    manager.process_detection(run_id, 100, track_id, "no identificado", 0.1)
    
    # Continuar
    for i in range(MIN_TRACK_FRAMES):
        alerted = manager.process_detection(run_id, i+200, track_id, "dron", 0.9)
    
    assert alerted
