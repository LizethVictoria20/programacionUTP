# PixelLab — Visor de imágenes con Flask

Proyecto académico de Computación Gráfica. Interfaz web responsive, backend Flask y procesamiento de imágenes con NumPy/OpenCV.

## Instalación (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

En Windows, activa el entorno con `.venv\Scripts\activate` y ejecuta `python app.py`.

Abre **http://127.0.0.1:5000** en tu navegador.

## Manual de usuario

1. Haz clic en **Seleccionar imagen** para cargar un archivo JPG, PNG o BMP.
2. Usa los deslizadores para modificar brillo, contraste, rotación, umbral, zoom y transparencia.
3. Selecciona canales RGB y CMY, zonas claras/oscuras, negativo o binarización.
4. Para fusionar, pulsa **Añadir segunda imagen** y ajusta la transparencia. **0 %** muestra totalmente la segunda imagen y **100 %** la oculta.
5. Para zoom, introduce las coordenadas X/Y del punto superior izquierdo y el factor de ampliación.
6. Pulsa **Histograma** para ver la distribución RGB y la luminosidad de la imagen procesada.
7. Pulsa **Exportar PNG** para descargar el resultado o **Restaurar** para reiniciar los controles.

## Organización

- `app.py`: servidor Flask, endpoints, carga, validación y exportación.
- `procesamiento.py`: transformaciones matemáticas y fusión de imágenes.
- `templates/index.html`: estructura de la interfaz.
- `static/style.css`: estilos responsive.
- `static/app.js`: eventos y actualización de la vista previa.

## Operaciones principales

- Brillo y contraste: `clip(pixel * contraste + brillo, 0, 255)`.
- Negativo: `255 - pixel`.
- Binarización: intensidad por encima del umbral pasa a 255; el resto a 0.
- Rotación: transformación afín de OpenCV con expansión del lienzo.
- Zoom: recorte desde X/Y seguido de redimensionamiento.
- Fusión: combinación ponderada de dos imágenes con el control de transparencia.
- Histograma: conteo de intensidades 0–255 por canal y luminosidad.

## Consideraciones

- Las imágenes se guardan temporalmente en memoria del servidor durante un máximo de 3 horas de inactividad; no hay base de datos ni cuentas de usuario.
- Se aceptan archivos de hasta 16 MB e imágenes de hasta 24 megapíxeles.
- El servidor de desarrollo Flask es solo para uso local; no lo expongas a internet con `debug=True`.
- La restauración reinicia los controles, pero conserva la segunda imagen cargada; si deseas eliminar la fusión, carga nuevamente la imagen principal.
