
import numpy as np

opcion = 0

while opcion != 11:

    print("\n===== TALLER 4 - NUMPY =====")
    print("1. Crear array unidimensional")
    print("2. Crear matriz 3x3")
    print("3. Sumar dos arrays")
    print("4. Calcular exponencial")
    print("5. Mostrar numeros pares")
    print("6. Generar numeros aleatorios")
    print("7. Calcular promedio")
    print("8. Crear array con valor 7")
    print("9. Sumar arrays con broadcasting")
    print("10. Cambiar forma de un array")
    print("11. Salir")

    opcion = int(input("Seleccione una opcion: "))

    if opcion == 1:
        numeros = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        print("Array:", numeros)

    elif opcion == 2:
        matriz = np.array([[1, 2, 3],
                           [4, 5, 6],
                           [7, 8, 9]])
        print("Matriz:")
        print(matriz)

    elif opcion == 3:
        array1 = np.array([1, 2, 3, 4, 5])
        array2 = np.array([1, 2, 3, 4, 5])
        suma = array1 + array2
        print("Resultado:", suma)

    elif opcion == 4:
        numeros = np.array([1, 2, 3, 4, 5])
        resultado = np.exp(numeros)
        print("Exponencial:", resultado)

    elif opcion == 5:
        numeros = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        pares = numeros[numeros % 2 == 0]
        print("Numeros pares:", pares)

    elif opcion == 6:
        numeros = np.random.rand(10)
        print("Numeros aleatorios:", numeros)

    elif opcion == 7:
        numeros = np.array([1, 2, 3, 4, 5])
        promedio = np.mean(numeros)
        print("Promedio:", promedio)

    elif opcion == 8:
        numeros = np.full(5, 7)
        print("Array:", numeros)

    elif opcion == 9:
        array1 = np.array([1, 2, 3])
        array2 = np.array([4, 5, 6])
        resultado = array1 + array2
        print("Resultado:", resultado)

    elif opcion == 10:
        numeros = np.array([1, 2, 3, 4, 5, 6])
        matriz = numeros.reshape(2, 3)
        print("Matriz:")
        print(matriz)

    elif opcion == 11:
        print("Gracias por utilizar el programa")

    else:
        print("Opcion incorrecta, intente nuevamente")
