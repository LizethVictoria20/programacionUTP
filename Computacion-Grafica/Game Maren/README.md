# MAREN: Hilos de Ceniza
Juego 2D de acción y plataformas (estilo metroidvania) hecho con Python + Pygame.

## Ejecutar
    pip install pygame
    python src/main.py

## Controles
Flechas / A D mover · Espacio/C/Z saltar · Shift/K esquive · X/J ráfaga del Espíritu de Seda (↑ alto, ↓ en el aire = pogo)
V/L lanzar aguja (2 seda) · F (mantener) curarse (3 seda) · ESC pausa (o botón MENÚ arriba) para volver al menú · M silenciar

## Estructura
src/graphics   Algoritmos manuales: Bresenham, punto medio, flood fill, scanline, Bézier, matrices 2D
src/entities   Jugador, enemigos (Rastrero, Polilla, jefe), partículas
src/scenes     Menú, juego, ayuda, créditos, puntajes, pantalla final
src/world      Carga de niveles JSON, fondo con parallax
src/utils      Física/colisiones, audio procedural, persistencia de puntajes
niveles/       nivel1-3.json (se regeneran con tools/generar_niveles.py)
data/          puntajes.json
