
import numpy as np
import matplotlib.pyplot as plt

A = np.arange(1, 16).reshape(3, 5)
D = np.random.rand(100)

opcion = 0

while opcion != 11:

    print("\n===== TALLER 6 =====")
    print("1. Crear matriz")
    print("2. Operaciones basicas")
    print("3. Acceso y slicing")
    print("4. Indexacion booleana")
    print("5. Algebra lineal")
    print("6. Estadisticas")
    print("7. Grafico seno y coseno")
    print("8. Grafico de dispersion")
    print("9. Histograma")
    print("10. Imagen en escala de grises")
    print("11. Salir")

    opcion = int(input("Seleccione una opcion: "))

    if opcion == 1:
        print("Matriz A:")
        print(A)

    elif opcion == 2:
        print("Suma:", np.sum(A))
        print("Media:", np.mean(A))
        print("Producto:", np.prod(A))

    elif opcion == 3:
        print("Elementos seleccionados:")
        print(A[1, 1:3])

    elif opcion == 4:
        B = A[A > 7]
        print("Numeros mayores que 7:", B)

    elif opcion == 5:
        C = np.array([[1, 2, 3],
                      [0, 1, 4],
                      [5, 6, 0]])

        print("Determinante:", np.linalg.det(C))
        print("Inversa:")
        print(np.linalg.inv(C))

    elif opcion == 6:
        print("Maximo:", np.max(D))
        print("Minimo:", np.min(D))
        print("Media:", np.mean(D))
        print("Desviacion:", np.std(D))

    elif opcion == 7:
        x = np.linspace(-2*np.pi, 2*np.pi, 100)

        plt.plot(x, np.sin(x), label="Seno")
        plt.plot(x, np.cos(x), label="Coseno")

        plt.title("Seno y coseno")
        plt.legend()
        plt.grid()
        plt.show()

    elif opcion == 8:
        indices = np.arange(100)

        plt.scatter(indices, D)
        plt.title("Grafico de dispersion")
        plt.xlabel("Indices")
        plt.ylabel("Valores")
        plt.show()

    elif opcion == 9:
        plt.hist(D, bins=10)
        plt.title("Histograma")
        plt.xlabel("Valores")
        plt.ylabel("Frecuencia")
        plt.show()

    elif opcion == 10:
        try:
            imagen = plt.imread("profile.jpg")
            gris = np.mean(imagen[:, :, :3], axis=2)

            plt.subplot(1, 2, 1)
            plt.imshow(imagen)
            plt.title("Original")
            plt.axis("off")

            plt.subplot(1, 2, 2)
            plt.imshow(gris, cmap="gray", vmin=0, vmax=255)
            plt.title("Grises")
            plt.axis("off")

            plt.show()

        except FileNotFoundError:
            print("No se encontro la profile.jpg")

    elif opcion == 11:
        print("Programa finalizado")

    else:
        print("Opcion incorrecta")
