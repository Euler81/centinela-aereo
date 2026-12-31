# Formato de Etiquetas (JSON)

Cada video debe tener un archivo .json asociado con el mismo nombre.
Estructura (Ejemplo Ficticio):

```json
{
  "video_id": "video_001",
  "annotations": [
    {
      "frame": 120,
      "object_id": 1,
      "bbox": [100, 150, 50, 30],
      "class": "dron"
    },
    {
      "frame": 121,
      "object_id": 1,
      "bbox": [105, 152, 50, 30],
      "class": "dron"
    }
  ]
}
```
*   `frame`: Número entero de cuadro.
*   `object_id`: Identificador único del objeto en el video.
*   `bbox`: Lista [x, y, width, height].
*   `class`: Una de ["dron", "ave", "avion"].
