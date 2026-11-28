# Graficador Interactivo 2D (Python + Pygame)

Proyecto de Computación Gráfica. Todos los trazos se rasterizan **a mano**
(no se usa `pygame.draw.*`); pygame solo abre la ventana, captura eventos y
pinta píxeles/spans con `Surface.fill`.

## Ejecución
```
pip install pygame
python main.py
python test_algoritmos.py     # pruebas de los algoritmos
```

## Estructura (lógica separada de la interfaz)
| Archivo | Responsabilidad |
|---|---|
| `algoritmos.py` | DDA, Bresenham (línea, circunferencia), elipse punto medio, Bézier cúbica, polígonos, relleno scanline. **Sin pygame.** |
| `figuras.py` | Clase `Figura`: guarda puntos de control, color, relleno y grosor; calcula contorno y relleno. **Sin pygame.** |
| `interfaz.py` | Ventana 800x600, paneles, eventos, vista previa y pintado de píxeles. |
| `main.py` | Punto de entrada. |
| `test_algoritmos.py` | Pruebas unitarias básicas. |

## Manual de uso
Ventana 1060x700 con tema oscuro: barra superior, panel izquierdo (figuras con iconos y acciones), lienzo blanco con cuadrícula, panel derecho (paleta, grosor y relleno) y barra de estado con coordenadas relativas al lienzo. Los botones tienen efecto *hover* y el cursor cambia a cruz sobre el lienzo. Los iconos, botones redondeados e interruptor también se dibujan con los algoritmos del proyecto (sin `pygame.draw`).

| Figura | Tecla | Cómo se dibuja |
|---|---|---|
| Línea DDA | 1 | Arrastrar de un extremo al otro |
| Línea Bresenham | 2 | Arrastrar |
| Circunferencia | 3 | Arrastrar desde el centro; la distancia es el radio |
| Elipse | 4 | Arrastrar la diagonal de su rectángulo contenedor |
| Rectángulo | 5 | Arrastrar la diagonal |
| Triángulo | 6 | Arrastrar el rectángulo contenedor (isósceles) |
| Polígono | 7 | Un clic por vértice; clic derecho o Enter para cerrar |
| Bézier cúbica | 8 | 4 clics (P0, P1, P2, P3); se ve la vista previa y el polígono de control |

Otras teclas: `F` relleno on/off · `+`/`-` grosor · `Z` deshacer · `C` limpiar · `S` guardar `lienzo.png` (sin la cuadrícula) · `Esc` cancelar trazo.
**Color:** al hacer clic en la paleta, el color se asigna a la figura seleccionada (cada tipo recuerda su color).

## Resumen de los algoritmos
- **DDA:** `pasos = max(|dx|,|dy|)`; se suma `(dx/pasos, dy/pasos)` y se redondea. Usa flotantes.
- **Bresenham (línea):** error acumulado entero (`err = dx - dy`); elige el pixel más cercano sin flotantes, en los 8 octantes.
- **Bresenham (circunferencia):** parámetro `d = 3 - 2r`; si `d<0` → `d += 4x+6`, si no → `d += 4(x-y)+10` y `y--`. Simetría de 8 puntos.
- **Elipse (punto medio):** dos regiones (pendiente > -1 y < -1) con parámetros de decisión `p1` y `p2`; simetría de 4 puntos.
- **Bézier cúbica:** `B(t)=(1-t)³P0+3(1-t)²t·P1+3(1-t)t²·P2+t³P3`; se muestrea `t` y se unen los puntos con Bresenham.
- **Relleno:** líneas de barrido con regla par-impar (polígonos); para circunferencia/elipse, relleno entre el mínimo y máximo x de cada fila.

## Guion sugerido para el video (3–5 min)
1. Presentar la estructura de módulos (algoritmos / figuras / interfaz).
2. Mostrar cada figura en vivo (líneas DDA vs Bresenham, círculo, elipse, polígono, Bézier).
3. Cambiar colores por tipo, activar relleno, grosor, deshacer y limpiar.
4. Explicar brevemente el código de DDA, Bresenham y Bézier.
