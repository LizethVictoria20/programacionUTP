"""Genera los niveles JSON (rejilla de 14 filas). Ejecutar: python tools/generar_niveles.py
Leyenda: # sólido | ^ púas | P inicio | E salida | c rastrero | f polilla | B jefe |
         o perla | h fragmento de máscara | b punto de descanso"""
import json
import os

ROWS = 14
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "niveles")


def build(cols, pits=(), plats=(), walls=(), items=(), spikes=()):
    g = [[" "] * cols for _ in range(ROWS)]
    for c in range(cols):
        g[0][c] = "#"
        g[12][c] = g[13][c] = "#"
    for r in range(ROWS):
        g[r][0] = g[r][cols - 1] = "#"
    for a, b in pits:
        for c in range(a, b + 1):
            g[12][c] = " "
            g[13][c] = "^"
    for r, a, b in plats:
        for c in range(a, b + 1):
            g[r][c] = "#"
    for c, r0, r1 in walls:
        for r in range(r0, r1 + 1):
            g[r][c] = "#"
    for a, b in spikes:
        for c in range(a, b + 1):
            g[11][c] = "^"
    for ch, r, c in items:
        if g[r][c] == " ":
            g[r][c] = ch
    return ["".join(r) for r in g]


def save(name, nombre, tema, musica, mapa):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump({"nombre": nombre, "tema": tema, "musica": musica, "mapa": mapa}, f, ensure_ascii=False, indent=1)


t1 = {"cielo_arriba": [20, 24, 40], "cielo_abajo": [64, 54, 84], "pilares": [30, 32, 54],
      "tile": [62, 60, 88], "acento": [170, 180, 230]}
t2 = {"cielo_arriba": [12, 34, 38], "cielo_abajo": [46, 82, 74], "pilares": [22, 54, 54],
      "tile": [48, 90, 86], "acento": [190, 240, 215]}
t3 = {"cielo_arriba": [38, 10, 26], "cielo_abajo": [96, 32, 54], "pilares": [54, 18, 36],
      "tile": [100, 42, 66], "acento": [245, 170, 180]}

# ---- Nivel 1: Sendero de Cenizas
it = [("P", 11, 3), ("E", 11, 86), ("b", 11, 45), ("h", 7, 58)]
for c in (8, 9, 10): it.append(("o", 11, c))
for c in (22, 23, 24): it.append(("o", 9, c))
for c in (34, 35): it.append(("o", 7, c))
for c in (48,): it.append(("o", 9, c))
for c in (56, 57): it.append(("o", 11, c))
for c in (76, 77): it.append(("o", 9, c))
for c in (14, 30, 38, 44, 55, 62, 72, 81): it.append(("c", 11, c))
it.append(("c", 9, 29))
m1 = build(90, pits=[(22, 24), (47, 49), (68, 70)],
           plats=[(10, 28, 31), (8, 33, 36), (10, 52, 55), (8, 57, 60), (10, 75, 78)],
           walls=[(40, 10, 11)], items=it)
save("nivel1.json", "Sendero de Cenizas", t1, "calma", m1)

# ---- Nivel 2: Jardín de Hilos
it = [("P", 11, 3), ("E", 11, 106), ("b", 11, 50), ("b", 11, 86), ("h", 7, 22), ("h", 7, 70)]
for c in (14, 15, 16, 17): it.append(("o", 8, c))
for c in (31, 32): it.append(("o", 8, c))
for c in (52, 53, 54): it.append(("o", 8, c))
for c in (73, 74): it.append(("o", 8, c))
for c in (93, 94): it.append(("o", 8, c))
for c in (8, 11, 21, 41, 47, 60, 67, 80, 90, 99, 103): it.append(("c", 11, c))
for c in (26, 44, 63, 84, 100): it.append(("f", 7, c))
m2 = build(110, pits=[(15, 18), (30, 33), (52, 55), (72, 75), (92, 95)],
           plats=[(10, 20, 24), (8, 26, 28), (10, 36, 40), (10, 56, 60), (8, 64, 68), (10, 78, 82), (8, 97, 101)],
           walls=[(26, 10, 11), (46, 10, 11), (88, 10, 11)], spikes=[(38, 39), (62, 63), (84, 85)], items=it)
save("nivel2.json", "Jardín de Hilos", t2, "bosque", m2)

# ---- Nivel 3: Sala de la Tejedora (arena)
it = [("P", 11, 3), ("B", 11, 24), ("E", 11, 29), ("h", 7, 7), ("h", 7, 20), ("b", 11, 2)]
for c in (6, 7, 8): it.append(("o", 8, c))
m3 = build(32, plats=[(9, 5, 9), (9, 18, 22), (6, 12, 16)], items=it)
save("nivel3.json", "Sala de la Tejedora", t3, "jefe", m3)
print("Niveles generados en", OUT)
