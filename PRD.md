# PRD

## Objetivo
Avisar cuando aparece un objeto aéreo en una cámara fija, seguirlo y describirlo.

## Usuarios (supuesto)
Operador de seguridad de una instalación o infraestructura crítica.

## MVP
- RF-01 Entrada: archivo de video o webcam (RTSP si hay cámara IP).
- RF-02 Detección de objetos en el cielo.
- RF-03 Seguimiento con ID y trayectoria.
- RF-04 Clase: dron, ave, avión, no identificado.
- RF-05 Caracterización: tamaño en píxeles, dirección, velocidad en px/s, duración.
- RF-06 Alerta de dron sostenido varios cuadros.
- RF-07 Tablero: video anotado, eventos, trayectoria, exportación CSV.

## Si hay tiempo
Distancia, altura y velocidad estimadas; segunda cámara para posición 3D; visión nocturna o térmica.

## Fuera de alcance
Contramedidas, reconocimiento de personas, cámaras móviles, varias sedes.

## Métricas (medir primero la línea base y después fijar metas)
- Recall y precisión por rango de tamaño en píxeles.
- Falsas alarmas por hora en video sin drones.
- FPS y demora de la alerta en el equipo de demo.
- Cambios de ID por trayectoria.

## Riesgos
| Riesgo | Mitigación |
|---|---|
| Objeto de pocos píxeles | Inferencia por recortes, mayor resolución, lente más cerrada |
| Aves, insectos, nubes, ramas | Clasificar por trayectoria, máscara de zonas, negativos en el entrenamiento |
| Noche y lluvia | Declarar las condiciones probadas |
| Demo en vivo imposible | Video grabado de respaldo |

Referencia: con 1920 px de ancho y 60° de campo horizontal, un dron de 0,3 m a 100 m ocupa unos 5 px.
