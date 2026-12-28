# AGENTS.md: reglas para agentes de IA

## Proyecto
Detección inteligente de móviles aéreos (Challenge Innovatón, logo VENG).
Detectar, seguir y caracterizar objetos aéreos de baja altura con cámaras comerciales, IA y visión computacional.
Bases, fechas, hardware, datos provistos y criterios: [A CONFIRMAR]. No inventar requisitos oficiales.

## Leer en este orden
PRD.md, ARCHITECTURE.md, DATA_SOURCES.md, TASKS.md

## Estructura
    src/config.py        lee .env
    src/pipeline.py      CLI: video -> detección -> seguimiento -> eventos
    src/video/           archivo, webcam, RTSP
    src/detection/       movimiento y modelo
    src/tracking/        identidad y trayectoria
    src/analysis/        caracterización y alertas
    src/storage/         SQLite y exportación
    app/main.py          solo interfaz
    scripts/             preparar datos, entrenar, evaluar
    data/sample/         clip corto con permiso de uso
    data/raw/, models/   no versionar
    tests/

## Comandos (a implementar)
    pip install -r requirements.txt
    python -m src.pipeline --source data/sample/demo.mp4
    streamlit run app/main.py
    python -m scripts.evaluate
    ruff check . && pytest

## Reglas
- Solo detección pasiva. Nada de interferir, derribar ni tomar control de aeronaves.
- Si no hay confianza suficiente, la clase es "no identificado".
- Altura, distancia y velocidad en unidades reales son estimaciones: mostrar el supuesto usado. Sin calibración ni tamaño supuesto, mostrar "no disponible".
- No inventar datos, etiquetas ni métricas. Datos sintéticos solo en tests, rotulados.
- Separar train/val/test por video, nunca por cuadros sueltos.
- Registrar origen y licencia de cada dataset, modelo y clip antes de usarlo.
- Sin reconocimiento de personas. No versionar videos con personas identificables ni credenciales.
- Una tarea de TASKS.md por vez, con su prueba. Preguntar antes de cambiar el alcance.
