# TALLER 8 - Manejo de matrices y procesamiento de imagenes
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
    if len(img.shape) == 2:          # si es de grises
        plt.imshow(img, cmap="gray", vmin=0, vmax=255)
    else:
        plt.imshow(img)
    plt.title(titulo)
    plt.axis("off")


# 1. Matriz de colores 3x3
def punto1():
    lado = 100
    m = np.zeros((300, 300, 3), dtype=np.uint8)
    # fila 1
    m[0:100, 0:100] = [0, 255, 255]        # cyan
    m[0:100, 100:200] = [255, 255, 255]    # blanco
    m[0:100, 200:300] = [255, 0, 0]        # rojo
    # fila 2
    m[100:200, 0:100] = [255, 0, 255]      # magenta
    m[100:200, 100:200] = [128, 128, 128]  # gris
    m[100:200, 200:300] = [0, 255, 0]      # verde
    # fila 3
    m[200:300, 0:100] = [255, 255, 0]      # amarillo
    m[200:300, 100:200] = [0, 0, 0]        # negro
    m[200:300, 200:300] = [0, 0, 255]      # azul
    return m


# 2. Barras de colores
def punto2():
    m = np.zeros((400, 528, 3), dtype=np.uint8)
    # barras de arriba (cada unidad mide 48 de ancho)
    m[0:300, 0:48] = [153, 153, 0]
    m[0:300, 48:144] = [0, 153, 153]
    m[0:300, 144:240] = [0, 153, 0]
    m[0:300, 240:336] = [153, 0, 153]
    m[0:300, 336:432] = [153, 0, 0]
    m[0:300, 432:528] = [0, 0, 153]
    # barras de abajo (grises)
    m[300:400, 0:48] = [150, 150, 150]
    m[300:400, 48:96] = [135, 135, 135]
    m[300:400, 96:144] = [118, 118, 118]
    m[300:400, 144:192] = [100, 100, 100]
    m[300:400, 192:240] = [80, 80, 80]
    m[300:400, 240:288] = [50, 50, 50]
    m[300:400, 288:336] = [30, 30, 30]
    m[300:400, 336:528] = [0, 0, 0]
    return m


# 3. Invertir colores
def invertir(img):
    return 255 - img


# 4. Capa roja
def capa_roja(img):
    r = img.copy()
    r[:, :, 1] = 0   # quito el verde
    r[:, :, 2] = 0   # quito el azul
    return r


# 5. Capa verde
def capa_verde(img):
    g = img.copy()
    g[:, :, 0] = 0   # quito el rojo
    g[:, :, 2] = 0   # quito el azul
    return g


# 6. Capa azul
def capa_azul(img):
    b = img.copy()
    b[:, :, 0] = 0   # quito el rojo
    b[:, :, 1] = 0   # quito el verde
    return b


# 7. Magenta (rojo y azul en 255, se deja el verde)
def magenta(img):
    m = img.copy()
    m[:, :, 0] = 255
    m[:, :, 2] = 255
    return m


# 8. Cyan (verde y azul en 255, se deja el rojo)
def cyan(img):
    c = img.copy()
    c[:, :, 1] = 255
    c[:, :, 2] = 255
    return c


# 9. Amarillo (rojo y verde en 255, se deja el azul)
def amarillo(img):
    a = img.copy()
    a[:, :, 0] = 255
    a[:, :, 1] = 255
    return a


# 10. Reconstruir la imagen con las capas R, G, B
def reconstruir(rojo, verde, azul):
    img = np.zeros(rojo.shape, dtype=np.uint8)
    img[:, :, 0] = rojo[:, :, 0]
    img[:, :, 1] = verde[:, :, 1]
    img[:, :, 2] = azul[:, :, 2]
    return img


# 11. Fusion sin ecualizar (promedio de las dos imagenes)
def fusion(img1, img2):
    # pongo la imagen 2 del mismo tamano que la 1
    alto = img1.shape[0]
    ancho = img1.shape[1]
    img2 = np.array(Image.fromarray(img2).resize((ancho, alto)))
    # uso int para que no se pase de 255
    f = (img1.astype(int) + img2.astype(int)) // 2
    return f.astype(np.uint8)


# 13. Ecualizar segun un factor
def ecualizar(img, factor):
    e = img.astype(float) * factor
    e[e > 255] = 255     # si se pasa de 255 lo dejo en 255
    e[e < 0] = 0
    return e.astype(np.uint8)


# 12. Fusion ecualizada (se multiplican las dos imagenes)
def fusion_ecualizada(img1, img2):
    alto = img1.shape[0]
    ancho = img1.shape[1]
    img2 = np.array(Image.fromarray(img2).resize((ancho, alto)))
    f = (img1.astype(float) / 255) * (img2.astype(float) / 255) * 255
    return f.astype(np.uint8)


# 14. Tecnica de promedio (en 3 capas)
def promedio(img):
    p = img.astype(int).sum(axis=2) // 3
    nueva = np.zeros(img.shape, dtype=np.uint8)
    nueva[:, :, 0] = p
    nueva[:, :, 1] = p
    nueva[:, :, 2] = p
    return nueva


# 15. Gris con promedio (R+G+B)/3
def gris_promedio(img):
    g = img.astype(int).sum(axis=2) // 3
    return g.astype(np.uint8)


# 16. Gris con luminosidad
def gris_luminosidad(img):
    r = img[:, :, 0].astype(float)
    g = img[:, :, 1].astype(float)
    b = img[:, :, 2].astype(float)
    gris = 0.21 * r + 0.72 * g + 0.07 * b
    return gris.astype(np.uint8)


# 17. Gris con tonalidad (midgray) = (maximo + minimo) / 2
def gris_midgray(img):
    maximo = img.max(axis=2).astype(int)
    minimo = img.min(axis=2).astype(int)
    gris = (maximo + minimo) // 2
    return gris.astype(np.uint8)


# ================= PROGRAMA PRINCIPAL =================
logo = leer("1.jpeg")  
imagen_a = leer("3.jpeg")
imagen_b = leer("4.jpg")
castillo = leer("2.png")

mostrar(punto1(), "Punto 1")
mostrar(punto2(), "Punto 2")

mostrar(invertir(logo), "Punto 3 - Invertida")
mostrar(capa_roja(logo), "Punto 4 - Capa roja")
mostrar(capa_verde(logo), "Punto 5 - Capa verde")
mostrar(capa_azul(logo), "Punto 6 - Capa azul")
mostrar(magenta(logo), "Punto 7 - Magenta")
mostrar(cyan(logo), "Punto 8 - Cyan")
mostrar(amarillo(logo), "Punto 9 - Amarillo")

rojo = capa_roja(logo)
verde = capa_verde(logo)
azul = capa_azul(logo)
mostrar(reconstruir(rojo, verde, azul), "Punto 10 - Reconstruida")

mostrar(fusion(imagen_a, imagen_b), "Punto 11 - Fusion sin ecualizar")
mostrar(fusion_ecualizada(imagen_a, imagen_b), "Punto 12 - Fusion ecualizada")

mostrar(ecualizar(castillo, 1.5), "Punto 13 - Ecualizada factor 1.5")
mostrar(promedio(castillo), "Punto 14 - Promedio")
mostrar(gris_promedio(castillo), "Punto 15 - Gris promedio")
mostrar(gris_luminosidad(castillo), "Punto 16 - Gris luminosidad")
mostrar(gris_midgray(castillo), "Punto 17 - Gris midgray")

plt.show()
