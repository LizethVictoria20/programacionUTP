# TALLER 10 - Imagenes termograficas
import numpy as np
import matplotlib.pyplot as plt


def analizar(nombre):
    print("=======", nombre, "=======")

    # ---------- leer la imagen termica ----------
    ImagenTiff = np.array(plt.imread(nombre))

    # si la imagen viene con varias capas, uso solo la primera
    if len(ImagenTiff.shape) == 3:
        ImagenTiff = ImagenTiff[:, :, 0]

    # dimensiones de la matriz
    filas = ImagenTiff.shape[0]
    columnas = ImagenTiff.shape[1]
    print("Filas:", filas, " Columnas:", columnas)

    # ---------- convertir los datos a grados centigrados ----------
    D = np.double(ImagenTiff)
    TemMin = -40
    TemMax = 160
    NBits = 14
    MatrizCenti = np.array((TemMax - TemMin) * D / 2**NBits + TemMin)

    # ================= PUNTO 1 =================
    # Promedio
    promedio = np.mean(MatrizCenti)

    # Mediana
    mediana = np.median(MatrizCenti)

    # Moda (redondeo a 2 decimales y busco el valor que mas se repite)
    valores, cuentas = np.unique(MatrizCenti.round(2), return_counts=True)
    moda = valores[np.argmax(cuentas)]

    # Temperatura maxima y sus coordenadas
    tempMax = np.max(MatrizCenti)
    posMax = np.where(MatrizCenti == tempMax) 
    yMax = posMax[0][0]
    xMax = posMax[1][0]

    # Temperatura minima y sus coordenadas
    tempMin = np.min(MatrizCenti)
    posMin = np.where(MatrizCenti == tempMin)
    yMin = posMin[0][0]
    xMin = posMin[1][0]

    print("Temperatura promedio:", round(promedio, 2))
    print("Temperatura mediana:", round(mediana, 2))
    print("Temperatura moda:", round(moda, 2))
    print("Temperatura maxima", round(tempMax, 2), " en el punto (", xMax, yMax, ")")
    print("Temperatura minima", round(tempMin, 2), " en el punto (", xMin, yMin, ")")

    # ================= PUNTOS 2, 3 y 4 =================
    fig = plt.figure("Imagen Termografica", figsize=(12, 5))

    # --- primer subplot: imagen termografica ---
    plt.subplot(1, 2, 1)
    plt.imshow(MatrizCenti, cmap=plt.cm.hot_r)
    plt.colorbar(shrink=.92)
    plt.title("Imagen termografica - " + nombre)

    # Punto 3: circulo magenta en la temperatura maxima
    plt.plot(xMax, yMax, "o", color="magenta")

    # Punto 4: rombo cian en la temperatura minima
    plt.plot(xMin, yMin, "D", color="cyan")

    # --- segundo subplot: histograma ---
    plt.subplot(1, 2, 2)

    # np.histogram organiza los datos de la matriz en un arreglo
    hist, bins = np.histogram(MatrizCenti, bins=100, density=True)

    # plt.hist grafica el histograma
    plt.hist(MatrizCenti.flatten(), bins=100, facecolor="green", alpha=0.5)
    plt.title("Histograma")
    plt.xlabel("Grados centigrados")
    plt.ylabel("Cantidad de pixeles")

    plt.tight_layout()
    plt.show()


# ================= PROGRAMA PRINCIPAL =================
analizar("FLIR_00088.tiff")
analizar("FLIR_00641.tiff")
analizar("FLIR_02399.tiff")
analizar("FLIR_06983.tiff")
