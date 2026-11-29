
import numpy as np
import matplotlib.pyplot as plt


# Matriz con las temperaturas de los cuatro sensores
matriz_temperaturas = np.array([
    [32, 34, 33, 35],
    [28, 29, 30, 31],
    [40, 42, 41, 43],
    [25, 27, 26, 28]
])


def mostrar_matriz():
    """Muestra las temperaturas registradas por los sensores."""
    print("\nMatriz de temperaturas:")
    print(matriz_temperaturas)


def analizar_sensores():
    """Calcula los promedios y temperaturas maximas por sensor."""
    promedios = np.mean(matriz_temperaturas, axis=1)
    maximas = np.max(matriz_temperaturas, axis=1)

    sensor_mayor = np.argmax(promedios) + 1

    print("\nPromedios por sensor:", promedios)
    print("Temperaturas maximas:", maximas)
    print("Sensor con mayor promedio:", sensor_mayor)

    print("El sensor 3 presenta la temperatura promedio mas alta.")


def analizar_sistema():
    """Calcula las temperaturas maxima, minima y promedio general."""
    maxima = np.max(matriz_temperaturas)
    minima = np.min(matriz_temperaturas)
    promedio = np.mean(matriz_temperaturas)

    print("\nTemperatura maxima:", maxima)
    print("Temperatura minima:", minima)
    print("Promedio general:", promedio)


def grafico_barras():
    """Muestra las temperaturas promedio en un grafico de barras."""
    promedios = np.mean(matriz_temperaturas, axis=1)
    sensores = ["S1", "S2", "S3", "S4"]

    plt.figure()
    plt.bar(sensores, promedios)

    plt.title("Temperatura promedio por sensor")
    plt.xlabel("Sensores")
    plt.ylabel("Temperatura promedio (°C)")
    plt.grid(axis="y")

    plt.show()


def grafico_sensor_3():
    """Muestra la variacion de temperatura del sensor 3."""
    temperaturas_sensor_3 = matriz_temperaturas[2]
    tiempos = [1, 2, 3, 4]

    plt.figure()
    plt.plot(tiempos, temperaturas_sensor_3, marker="o")

    plt.title("Temperatura del sensor 3")
    plt.xlabel("Instante de tiempo")
    plt.ylabel("Temperatura (°C)")
    plt.xticks(tiempos)
    plt.grid()

    plt.show()


def mostrar_menu():
    """Muestra el menu principal del programa."""
    print("\n===== ANALISIS DE TEMPERATURAS IoT =====")
    print("1. Mostrar matriz de temperaturas")
    print("2. Analizar temperaturas por sensor")
    print("3. Analisis estadistico del sistema")
    print("4. Grafico de barras por sensor")
    print("5. Grafico temporal del sensor 3")
    print("6. Salir")


# Programa principal
opcion = 0

while opcion != 6:

    mostrar_menu()

    try:
        opcion = int(input("Seleccione una opcion: "))
    except ValueError:
        print("Debe ingresar un numero.")
        continue

    if opcion == 1:
        mostrar_matriz()

    elif opcion == 2:
        analizar_sensores()

    elif opcion == 3:
        analizar_sistema()

    elif opcion == 4:
        grafico_barras()

    elif opcion == 5:
        grafico_sensor_3()

    elif opcion == 6:
        print("Programa finalizado")

    else:
        print("Opcion incorrecta, intente nuevamente")
