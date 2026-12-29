# 🛰️ Centinela Aéreo

**Ver, seguir, registrar.** Monitoreo de objetos aéreos de baja altura con cámaras comerciales y visión computacional.

Proyecto para el Challenge Innovatón *Detección inteligente de móviles aéreos*.

> **Estado: prototipo.** Detecta y sigue objetos en movimiento. Todavía **no distingue** drones, aves o aviones, no emite alertas y no fue probado con drones reales.

## El problema
Un dron que vuela bajo cerca de una instalación crítica es pequeño, rápido y fácil de pasar por alto. La pregunta del desafío es cuánto se puede lograr con una cámara común y software abierto.

## Cómo funciona
![Etapas del sistema](docs/img/como-funciona.svg)

## Zoom del análisis
![Ampliación de dos objetos detectados](docs/img/zoom-analisis.png)

| Paso | Qué hace | Dato que produce |
|---|---|---|
| Fondo | MOG2 aprende cómo se ve la escena quieta | Zonas que cambian |
| Confirmación | Exige 10 cuadros seguidos para descartar ruido | Track confirmado |
| Trayectoria | Une las posiciones del mismo objeto | Duración, dirección y velocidad en px/s |

**Lo difícil:** a distancia un dron ocupa muy pocos píxeles; las nubes, las ramas y el temblor de la cámara también se mueven; y con una sola cámara sin calibrar no se puede medir la altura real.

## Probalo en 3 pasos (Windows)
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app/main.py

En el tablero:
- **Video:** subí una grabación de cámara fija.
- **Cámara en vivo:** webcam o celular conectado a la PC.
- **Resultados:** tracks, trayectorias y CSV.

Desde la consola (se sale con `q`):

    .\.venv\Scripts\python.exe -m src.pipeline --source 0 --show

## Pruebas
    .\.venv\Scripts\python.exe -m pytest tests -q
    .\.venv\Scripts\python.exe -m ruff check src app tests

## Hoja de ruta
- [x] Video, cámara, movimiento, seguimiento y registro
- [x] Tablero con video y cámara
- [ ] Calibrar con video real
- [ ] Datos y modelo para clasificar
- [ ] Alertas
- [ ] Estimación de distancia y altura

## Uso responsable
Solo detección pasiva: no interfiere ni actúa sobre aeronaves. No reconoce personas. La cámara en vivo no graba video. Respetá la privacidad y la normativa local al filmar.

Más detalle en [PRD](PRD.md), [Arquitectura](ARCHITECTURE.md) y [Fuentes de datos](DATA_SOURCES.md).
