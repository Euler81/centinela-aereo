# 🛰️ Centinela Aéreo

**Ver, seguir, registrar.** Monitoreo de objetos aéreos de baja altura con cámaras comerciales y visión computacional.

Proyecto para el Challenge Innovatón *Detección inteligente de móviles aéreos*.

> **Estado: prototipo.** Detecta y sigue objetos en movimiento y, con el modelo descargado, intenta clasificarlos como dron, ave o avión. La clasificación es experimental y no fue probada con grabaciones propias de cámara fija.

## El tablero
![Tablero de Centinela Aéreo con dos trayectorias](docs/img/tablero.png)

*Resultado sobre `data/sample/demo.mp4`, un video sintético.*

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

## Cómo se usa (Windows)
Necesitás Python 3.11 o superior y Git.

### 1. Instalar (una sola vez)
```powershell
git clone https://github.com/Euler81/centinela-aereo.git
cd centinela-aereo
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Abrir el tablero
```powershell
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```
Se abre en <http://localhost:8501>. Para cerrarlo, `Ctrl+C` en la terminal.

### 3. Analizar
- **Video:** en la pestaña *Video*, subí `data\sample\demo.mp4` o una grabación propia y tocá *Analizar video*.
- **Cámara en vivo:** elegí el número de cámara (0 suele ser la principal) y la duración, y tocá *Iniciar cámara*. Dejala fija.

### 4. Leer los resultados
En la pestaña *Resultados* elegí una ejecución (la primera es la más reciente).

| Dato | Qué significa |
|---|---|
| Objetos seguidos | Cantidad de trayectorias confirmadas |
| Mayor permanencia | Tiempo del objeto que más se vio |
| Velocidad máxima | En píxeles por segundo, no en km/h |
| Alertas | Objetos reconocidos como dron durante varios cuadros seguidos |
| Mapa de trayectorias | Recorrido en la imagen; el círculo es el último punto |

Con *Descargar tracks (CSV)* te llevás la tabla.

### Desde la consola
```powershell
.\.venv\Scripts\python.exe -m src.pipeline --source data\sample\demo.mp4 --show
```
Usá `--source 0` para la cámara. Se sale con `q`.

## Modelo de clasificación (opcional)
```powershell
.\.venv\Scripts\python.exe scripts\download_model.py
```
YOLO11s de [JeyaVardhan-L](https://github.com/JeyaVardhan-L/Train_YOLO_Customdataset) (código MIT), entrenado con un [dataset de Roboflow](https://universe.roboflow.com/subhranil-dey-wttsv/drone-detection-axkso/dataset/3) (CC BY 4.0) y ejecutado con Ultralytics (AGPL-3.0).

Medido sobre 592 imágenes de la validación de su autor (una de cada tres): dron, precisión 0,90 y recall 0,86; ave, 0,84 y 0,77; avión, 0,89 y 0,85. No son métricas de este sistema completo ni de cámaras propias.

## Pruebas
    .\.venv\Scripts\python.exe -m pytest tests -q
    .\.venv\Scripts\python.exe -m ruff check src app tests scripts

## Hoja de ruta
- [x] Video, cámara, movimiento, seguimiento y registro
- [x] Tablero con video y cámara
- [ ] Calibrar con video real
- [x] Separación de datos por video
- [x] Clasificador externo integrado (experimental)
- [ ] Videos propios etiquetados para medir y ajustar
- [x] Lógica de alertas y aviso en el tablero
- [ ] Estimación de distancia y altura

## Uso responsable
Solo detección pasiva: no interfiere ni actúa sobre aeronaves. No reconoce personas. La cámara en vivo no graba video. Respetá la privacidad y la normativa local al filmar.

Más detalle en [PRD](PRD.md), [Arquitectura](ARCHITECTURE.md) y [Fuentes de datos](DATA_SOURCES.md).
