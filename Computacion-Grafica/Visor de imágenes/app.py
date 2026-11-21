"""Visor de imágenes web — Flask. Ejecutar: python app.py"""
from io import BytesIO
from pathlib import Path
from uuid import uuid4
import time
import threading

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from flask import Flask, jsonify, render_template, request, send_file
from PIL import Image, UnidentifiedImageError
from procesamiento import transformar, fusionar

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
# Almacenamiento temporal por sesión de edición; no se escriben imágenes al disco.
SESSIONS = {}
LOCK = threading.Lock()
TTL = 60 * 60 * 3


def get_session():
    key = request.form.get('session') or request.args.get('session')
    with LOCK:
        record = SESSIONS.get(key)
        if not record or time.time() - record['updated'] > TTL:
            SESSIONS.pop(key, None)
            return None
        record['updated'] = time.time()
        return record


def read_image(file):
    if not file or not file.filename or Path(file.filename).suffix.lower() not in ('.jpg', '.jpeg', '.png', '.bmp'):
        raise ValueError('Selecciona una imagen JPG, PNG o BMP.')
    try:
        raw = file.read()
        with Image.open(BytesIO(raw)) as img:
            if img.width * img.height > 24_000_000:
                raise ValueError('La imagen supera el límite de 24 megapíxeles.')
            return np.asarray(img.convert('RGB')).copy()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError('No se pudo abrir la imagen o es demasiado grande.') from exc


def png_response(array, download=False):
    out = BytesIO()
    Image.fromarray(array).save(out, format='PNG')
    out.seek(0)
    return send_file(out, mimetype='image/png', as_attachment=download,
                     download_name='imagen_editada.png' if download else None)


def boolean(name, default=False):
    return request.form.get(name, 'true' if default else 'false') == 'true'


def number(name, default, low, high):
    try:
        value = float(request.form.get(name, default))
        if not np.isfinite(value):
            raise ValueError()
        return max(low, min(high, value))
    except (TypeError, ValueError):
        return default


def processed(record):
    base = record['original']
    if record['secondary'] is not None:
        # 0: secundaria opaca; 1: secundaria invisible, según el enunciado.
        base = fusionar(base, record['secondary'], number('transparency', 0.5, 0, 1))
    return transformar(
        base, brillo=number('brightness', 0, -100, 100),
        contraste=number('contrast', 1, 0, 3),
        rotacion=number('rotation', 0, 0, 360),
        zona=request.form.get('zone', 'Ninguna') if request.form.get('zone') in ('Ninguna', 'Claras', 'Oscuras') else 'Ninguna',
        rgb=tuple(boolean(c, True) for c in ('red', 'green', 'blue')),
        cmy=tuple(boolean(c) for c in ('cyan', 'magenta', 'yellow')),
        negativo=boolean('negative'), binarizar=boolean('binary'),
        umbral=int(number('threshold', 128, 0, 255)),
        zoom=number('zoom', 1, 1, 8),
        x=int(number('x', 0, 0, 100000)), y=int(number('y', 0, 0, 100000))
    )


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/api/upload')
def upload():
    try:
        img = read_image(request.files.get('image'))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    key = uuid4().hex
    with LOCK:
        for old_key in list(SESSIONS):
            if time.time() - SESSIONS[old_key]['updated'] > TTL:
                del SESSIONS[old_key]
        SESSIONS[key] = {'original': img, 'secondary': None, 'updated': time.time()}
    return jsonify(session=key, width=img.shape[1], height=img.shape[0])


@app.post('/api/secondary')
def secondary():
    record = get_session()
    if record is None:
        return jsonify(error='Carga primero la imagen principal.'), 404
    try:
        record['secondary'] = read_image(request.files.get('image'))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(ok=True)


@app.post('/api/render')
def render():
    record = get_session()
    if record is None:
        return jsonify(error='Sesión caducada. Vuelve a cargar la imagen.'), 404
    return png_response(processed(record))


@app.post('/api/download')
def download():
    record = get_session()
    if record is None:
        return jsonify(error='Sesión caducada. Vuelve a cargar la imagen.'), 404
    return png_response(processed(record), download=True)


@app.post('/api/histogram')
def histogram():
    record = get_session()
    if record is None:
        return jsonify(error='Sesión caducada. Vuelve a cargar la imagen.'), 404
    img = processed(record)
    fig, ax = plt.subplots(figsize=(9, 4), facecolor='#171b23')
    ax.set_facecolor('#171b23')
    for i, (name, color) in enumerate([('Rojo', '#ff646c'), ('Verde', '#5bd4a3'), ('Azul', '#6ea8ff')]):
        counts = np.bincount(img[:, :, i].ravel(), minlength=256)
        ax.plot(range(256), counts, color=color, label=name, linewidth=1.3)
    luminosity = np.mean(img, axis=2).astype('uint8')
    ax.plot(range(256), np.bincount(luminosity.ravel(), minlength=256), color='#dddddd', alpha=.55, label='Luminosidad')
    ax.tick_params(colors='#a8b0c0')
    ax.set_xlabel('Intensidad (0–255)', color='#a8b0c0')
    ax.set_ylabel('Píxeles', color='#a8b0c0')
    ax.legend(facecolor='#252b36', labelcolor='white')
    fig.tight_layout()
    output = BytesIO()
    fig.savefig(output, format='png', dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)
    output.seek(0)
    return send_file(output, mimetype='image/png')


@app.errorhandler(413)
def too_large(_):
    return jsonify(error='Archivo demasiado grande (máximo 16 MB).'), 413


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
