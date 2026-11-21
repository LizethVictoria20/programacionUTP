"""Operaciones de procesamiento para el visor. Imágenes en RGB uint8."""
import cv2
import numpy as np
from PIL import Image


def abrir_imagen(ruta):
    with Image.open(ruta) as im:
        return np.array(im.convert('RGB'))


def guardar_imagen(ruta, imagen):
    Image.fromarray(imagen).save(ruta)


def transformar(imagen, brillo=0, contraste=1.0, rotacion=0, zona='Ninguna',
                rgb=(True, True, True), cmy=(False, False, False),
                negativo=False, binarizar=False, umbral=128,
                zoom=1.0, x=0, y=0):
    """Aplica transformaciones sobre una copia, sin modificar el original."""
    a = np.clip(imagen.astype(np.float32) * contraste + brillo, 0, 255).astype(np.uint8)
    if zona == 'Claras':
        mascara = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY) >= 128
        a[mascara] = np.clip(a[mascara].astype(np.int16) + 45, 0, 255).astype(np.uint8)
    elif zona == 'Oscuras':
        mascara = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY) < 128
        a[mascara] = np.clip(a[mascara].astype(np.int16) + 45, 0, 255).astype(np.uint8)
    for i, activo in enumerate(rgb):
        if not activo:
            a[:, :, i] = 0
    # CMY es complementario a RGB: activar cada opción elimina el canal opuesto.
    for i, activo in enumerate(cmy):
        if activo:
            a[:, :, i] = 0
    if negativo:
        a = 255 - a
    if binarizar:
        gris = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        _, gris = cv2.threshold(gris, int(umbral), 255, cv2.THRESH_BINARY)
        a = cv2.cvtColor(gris, cv2.COLOR_GRAY2RGB)
    if zoom > 1:
        alto, ancho = a.shape[:2]
        w = max(1, round(ancho / zoom))
        h = max(1, round(alto / zoom))
        x = int(np.clip(x, 0, ancho - w))
        y = int(np.clip(y, 0, alto - h))
        a = cv2.resize(a[y:y+h, x:x+w], (ancho, alto), interpolation=cv2.INTER_LINEAR)
    if rotacion % 360:
        alto, ancho = a.shape[:2]
        centro = (ancho / 2, alto / 2)
        matriz = cv2.getRotationMatrix2D(centro, rotacion, 1)
        coseno, seno = abs(matriz[0, 0]), abs(matriz[0, 1])
        nuevo_ancho = int(alto * seno + ancho * coseno)
        nuevo_alto = int(alto * coseno + ancho * seno)
        matriz[0, 2] += nuevo_ancho / 2 - centro[0]
        matriz[1, 2] += nuevo_alto / 2 - centro[1]
        a = cv2.warpAffine(a, matriz, (nuevo_ancho, nuevo_alto),
                           borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    return a


def fusionar(principal, secundaria, transparencia):
    """0 = segunda opaca; 1 = segunda invisible (criterio de página 6)."""
    alto, ancho = principal.shape[:2]
    secundaria = cv2.resize(secundaria, (ancho, alto))
    return cv2.addWeighted(principal, float(transparencia), secundaria,
                           1 - float(transparencia), 0)
