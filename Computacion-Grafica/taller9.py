# TALLER 9 - Transformaciones
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image


# ---------- funcion para leer una imagen ----------
def leer(nombre):
    img = Image.open(nombre).convert("RGB")
    return np.array(img)


# ---------- funcion para mostrar una imagen ----------
def mostrar(img, titulo):
    plt.figure()
    if len(img.shape) == 2:
        plt.imshow(img, cmap="gray", vmin=0, vmax=255)
    else:
        plt.imshow(img)
    plt.title(titulo)
    plt.axis("off")
    plt.show()


# 1. Brillo: se le suma el factor a todos los pixeles
#    factor positivo = mas brillo, factor negativo = menos brillo
def brillo(img, factor):
    nueva = img.astype(int) + factor
    nueva[nueva > 255] = 255     # no puede pasar de 255
    nueva[nueva < 0] = 0         # no puede ser menor que 0
    return nueva.astype(np.uint8)


# 2. Brillo de un solo canal (0 = rojo, 1 = verde, 2 = azul)
def brillo_canal(img, canal, factor):
    nueva = img.astype(int)
    nueva[:, :, canal] = nueva[:, :, canal] + factor
    nueva[nueva > 255] = 255
    nueva[nueva < 0] = 0
    return nueva.astype(np.uint8)


# 3. Contraste: se alejan (o acercan) los pixeles del valor medio 128
#    factor mayor que 1 = mas contraste, menor que 1 = menos contraste
def contraste(img, factor):
    nueva = (img.astype(float) - 128) * factor + 128
    nueva[nueva > 255] = 255
    nueva[nueva < 0] = 0
    return nueva.astype(np.uint8)


# 4. Zoom: se recorta una parte de la imagen y se agranda
#    (x1, y1) es la esquina de arriba-izquierda y (x2, y2) la de abajo-derecha
def zoom(img, x1, y1, x2, y2, aumento):
    parte = img[y1:y2, x1:x2]
    # cada pixel se repite "aumento" veces hacia abajo y hacia la derecha
    grande = np.repeat(parte, aumento, axis=0)
    grande = np.repeat(grande, aumento, axis=1)
    return grande


# 5. Binarizar: pixeles claros = 255 (blanco), pixeles oscuros = 0 (negro)
def binarizar(img, umbral):
    gris = img.astype(int).sum(axis=2) // 3     # primero la paso a grises
    binaria = np.zeros(gris.shape, dtype=np.uint8)
    binaria[gris > umbral] = 255
    return binaria


# 6. Rotar la imagen un angulo (en grados) alrededor de su centro
#    Lo que queda por fuera de la imagen se pinta de negro
def rotar(img, angulo):
    alto = img.shape[0]
    ancho = img.shape[1]
    cy = alto / 2
    cx = ancho / 2
    a = np.radians(angulo)

    nueva = np.zeros(img.shape, dtype=np.uint8)   # imagen negra

    # y, x tienen la posicion de cada pixel de la imagen nueva
    y, x = np.indices((alto, ancho))
    x0 = x - cx
    y0 = y - cy

    # para cada pixel nuevo busco de que pixel de la imagen original viene
    x_orig = np.cos(a) * x0 + np.sin(a) * y0 + cx
    y_orig = -np.sin(a) * x0 + np.cos(a) * y0 + cy
    x_orig = np.round(x_orig).astype(int)
    y_orig = np.round(y_orig).astype(int)

    # solo copio los que caen dentro de la imagen original
    dentro = (x_orig >= 0) & (x_orig < ancho) & (y_orig >= 0) & (y_orig < alto)
    nueva[dentro] = img[y_orig[dentro], x_orig[dentro]]
    return nueva


# 7. Histograma de cada capa (rojo, verde y azul)
def histogramas(img):
    plt.figure(figsize=(12, 4))

    plt.subplot(1, 3, 1)
    plt.hist(img[:, :, 0].flatten(), bins=256, range=(0, 256), color="red")
    plt.title("Histograma Capa roja")

    plt.subplot(1, 3, 2)
    plt.hist(img[:, :, 1].flatten(), bins=256, range=(0, 256), color="green")
    plt.title("Histograma Capa verde")

    plt.subplot(1, 3, 3)
    plt.hist(img[:, :, 2].flatten(), bins=256, range=(0, 256), color="blue")
    plt.title("Histograma Capa azul")

    plt.tight_layout()
    plt.show()


# ================= PROGRAMA PRINCIPAL =================
# Cambiar los nombres por las imagenes que se tengan
boticaria = leer("1.jpeg")   # para los puntos 1, 2 y 3
boticaria2 = leer("2.png")           # para los puntos 4, 5, 6 y 7

# Punto 1
mostrar(boticaria, "Original")
mostrar(brillo(boticaria, 100), "Punto 1 - Mas brillo")
mostrar(brillo(boticaria, -100), "Punto 1 - Menos brillo")

# Punto 2 (canal 0 = rojo)
mostrar(brillo_canal(boticaria, 0, 100), "Punto 2 - Mas brillo en rojo")
mostrar(brillo_canal(boticaria, 1, 100), "Punto 2 - Mas brillo en verde")
mostrar(brillo_canal(boticaria, 2, -100), "Punto 2 - Menos brillo en azul")

# Punto 3
mostrar(contraste(boticaria, 2), "Punto 3 - Mas contraste")
mostrar(contraste(boticaria, 0.5), "Punto 3 - Menos contraste")

# Punto 4 (zoom a la parte de la izquierda del boticaria2)
alto = boticaria2.shape[0]
ancho = boticaria2.shape[1]
mostrar(boticaria2, "boticaria2 original")
mostrar(zoom(boticaria2, 0, 0, ancho // 3, alto // 3, 3), "Punto 4 - Zoom")

# Punto 5
mostrar(binarizar(boticaria2, 128), "Punto 5 - Binarizada")

# Punto 6
mostrar(rotar(boticaria2, 30), "Punto 6 - Rotada 30 grados")

# Punto 7
histogramas(boticaria2)
