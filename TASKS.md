# Tareas
## Fase 0: confirmar (equipo humano)
- [ ] Bases: fechas, entregables, criterios, licencias admitidas
- [ ] Cámara, equipo de demo (GPU o CPU) y datos provistos
- [ ] Solicitar Drone-vs-Bird
- [ ] Grabar o conseguir un clip de muestra con permiso
## Fase 1: base
- [x] Estructura, config, dependencias con versiones probadas
- [x] Lectura de video (test: clip sintético, fin de archivo)
- [x] Movimiento (test: punto móvil detectado, fondo quieto sin detecciones)
- [x] Seguimiento (test: ID estable, oclusión breve)
- [ ] SQLite y CSV
## Fase 2: modelo
- [ ] Preparar datos con separación por video
- [ ] Ajustar detector y guardar configuración
- [ ] scripts/evaluate con las métricas del PRD
## Fase 3: producto
- [ ] Caracterización y alertas (test: alerta solo si persiste)
- [ ] Tablero
## Fase 4: si hay tiempo
- [ ] Estimación de distancia y altura
- [ ] Segunda cámara
## Fase 5: entrega
- [ ] Prueba en la escena real y revisión de falsos positivos
- [ ] Video de respaldo, demo y pitch
