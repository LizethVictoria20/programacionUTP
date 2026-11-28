"""
interfaz.py - Interfaz gráfica con pygame (eventos, paneles, renderizado).

Importante: NO se usa pygame.draw.*. Todo trazo (figuras, iconos, botones
redondeados, interruptores) se obtiene de algoritmos.py o de rellenos por
spans horizontales, y se pinta con Surface.fill.
"""
import math
import pygame
import algoritmos as alg
from figuras import Figura, TIPOS

# ---- Distribución de la ventana --------------------------------------
ANCHO, ALTO = 1060, 700
BARRA_SUP, BARRA_INF, PANEL = 44, 28, 160
CANVAS = pygame.Rect(PANEL + 12, BARRA_SUP + 12,
                     ANCHO - 2 * PANEL - 24, ALTO - BARRA_SUP - BARRA_INF - 24)

# ---- Tema oscuro ------------------------------------------------------
BG, PANEL_C, BARRA_C = (30, 32, 40), (38, 41, 52), (22, 24, 31)
BTN, BTN_HOV = (52, 56, 72), (68, 73, 95)
ACENTO, ACENTO_HOV = (99, 102, 241), (122, 125, 255)
PELIGRO, PELIGRO_HOV = (122, 52, 62), (168, 62, 76)
TXT, TXT_MUT, LINEA = (235, 237, 245), (139, 146, 168), (60, 64, 82)
SOMBRA, BLANCO = (16, 17, 23), (255, 255, 255)

# Paleta de dibujo (2 columnas x 5 filas)
PALETA = [(17, 24, 39), (255, 255, 255), (148, 163, 184), (239, 68, 68),
          (249, 115, 22), (250, 204, 21), (34, 197, 94), (59, 130, 246),
          (168, 85, 247), (236, 72, 153)]

HERRAMIENTAS = [("dda", "DDA", pygame.K_1), ("bresenham", "Bresenham", pygame.K_2),
                ("circunferencia", "Círculo", pygame.K_3), ("elipse", "Elipse", pygame.K_4),
                ("rectangulo", "Rectángulo", pygame.K_5), ("triangulo", "Triángulo", pygame.K_6),
                ("poligono", "Polígono", pygame.K_7), ("bezier", "Bézier", pygame.K_8)]
ARRASTRE = {"dda", "bresenham", "circunferencia", "elipse", "rectangulo", "triangulo"}

AYUDAS = {
    "dda": "Arrastra para trazar una línea con el algoritmo DDA",
    "bresenham": "Arrastra para trazar una línea con Bresenham",
    "circunferencia": "Arrastra desde el centro; la distancia es el radio",
    "elipse": "Arrastra la diagonal del rectángulo que contiene la elipse",
    "rectangulo": "Arrastra de una esquina a la opuesta",
    "triangulo": "Arrastra el rectángulo que contiene al triángulo",
    "poligono": "Un clic por vértice · clic derecho o Enter para cerrar",
    "bezier": "4 clics: P0, P1, P2 y P3 (puntos de control)",
}


# ======================================================================
# Utilidades de pintado (sin pygame.draw)
# ======================================================================
def pintar_pixeles(surf, pixeles, color, grosor=1):
    """Pinta cada pixel como un cuadrado de 'grosor' px (respeta el clip)."""
    o = grosor // 2
    for x, y in pixeles:
        surf.fill(color, (x - o, y - o, grosor, grosor))


def pintar_spans(surf, spans, color):
    for y, xa, xb in spans:
        surf.fill(color, (xa, y, xb - xa + 1, 1))


def pintar_borde(surf, rect, color):
    x0, y0, x1, y1 = rect.left, rect.top, rect.right - 1, rect.bottom - 1
    pintar_pixeles(surf, alg.poligono([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), color)


def pintar_figura(surf, fig):
    pintar_spans(surf, fig.spans(), fig.color)
    pintar_pixeles(surf, fig.contorno(), fig.color, fig.grosor)


def rect_redondeado(surf, rect, radio, color):
    """Rectángulo con esquinas redondeadas, por spans horizontales."""
    rect = pygame.Rect(rect)
    r = max(0, min(radio, rect.w // 2, rect.h // 2))
    for i in range(rect.h):
        if i < r:
            dy = r - i - 0.5
        elif i >= rect.h - r:
            dy = i - (rect.h - r) + 0.5
        else:
            dy = 0
        inset = round(r - math.sqrt(max(r * r - dy * dy, 0))) if dy else 0
        surf.fill(color, (rect.x + inset, rect.y + i, rect.w - 2 * inset, 1))


def borde_redondeado(surf, rect, radio, relleno, borde):
    rect_redondeado(surf, rect, radio, borde)
    rect_redondeado(surf, pygame.Rect(rect).inflate(-2, -2), max(radio - 1, 0), relleno)


def circulo_relleno(surf, cx, cy, r, color):
    pintar_spans(surf, alg.rellenar_desde_contorno(alg.bresenham_circunferencia(cx, cy, r)), color)


def pintar_icono(surf, tipo, cx, cy, color, s=14):
    """Icono de cada herramienta, dibujado con los propios algoritmos."""
    if tipo == "dda":                      # línea punteada: se ven los píxeles del DDA
        pts = alg.dda(cx - s, cy + s, cx + s, cy - s)
        pintar_pixeles(surf, pts[::5], color, 3)
    elif tipo == "bresenham":
        pintar_pixeles(surf, alg.bresenham_linea(cx - s, cy + s, cx + s, cy - s), color, 2)
    elif tipo == "circunferencia":
        pintar_pixeles(surf, alg.bresenham_circunferencia(cx, cy, s), color, 2)
    elif tipo == "elipse":
        pintar_pixeles(surf, alg.elipse(cx, cy, s, int(s * 0.65)), color, 2)
    elif tipo == "rectangulo":
        v = alg.vertices_rectangulo((cx - s, cy - int(s * .7)), (cx + s, cy + int(s * .7)))
        pintar_pixeles(surf, alg.poligono(v), color, 2)
    elif tipo == "triangulo":
        v = alg.vertices_triangulo((cx - s, cy - s), (cx + s, cy + s))
        pintar_pixeles(surf, alg.poligono(v), color, 2)
    elif tipo == "poligono":
        v = [(round(cx + s * math.cos(math.radians(-90 + 72 * k))),
              round(cy + s * math.sin(math.radians(-90 + 72 * k)))) for k in range(5)]
        pintar_pixeles(surf, alg.poligono(v), color, 2)
    elif tipo == "bezier":
        p = [(cx - s, cy + int(s * .6)), (cx - int(s * .4), cy - int(s * 1.4)),
             (cx + int(s * .4), cy + int(s * 1.4)), (cx + s, cy - int(s * .6))]
        pintar_pixeles(surf, alg.bezier_cubica(*p), color, 2)
        for q in (p[0], p[3]):
            circulo_relleno(surf, q[0], q[1], 3, color)


class Boton:
    """estilo: 'herr' (icono+etiqueta), 'accion', 'peligro', 'mini', 'toggle'."""
    def __init__(self, rect, etiqueta, accion, estilo="accion", tipo=None, atajo=""):
        self.rect, self.etiqueta, self.accion = pygame.Rect(rect), etiqueta, accion
        self.estilo, self.tipo, self.atajo = estilo, tipo, atajo


class Graficador:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Graficador interactivo 2D - Computación Gráfica")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        nombres = "segoeui,helveticaneue,arial,dejavusans,freesans"
        self.f_norm = pygame.font.SysFont(nombres, 15)
        self.f_peq = pygame.font.SysFont(nombres, 12)
        self.f_sec = pygame.font.SysFont(nombres, 12, bold=True)
        self.f_tit = pygame.font.SysFont(nombres, 20, bold=True)
        self.reloj = pygame.time.Clock()

        self.figuras = []
        self.lienzo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)   # solo las figuras
        self.fondo = self._crear_fondo()                               # blanco + cuadrícula
        self.herramienta = "bresenham"
        self.colores = {t: PALETA[0] for t in TIPOS}   # un color por tipo de figura
        self.relleno = False
        self.grosor = 1
        self.puntos = []
        self.arrastrando = False
        self.corriendo = True
        self.mensaje = AYUDAS[self.herramienta]
        self.cursor_actual = None
        self._crear_botones()
        self.repintar()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _crear_fondo(self):
        fondo = pygame.Surface(CANVAS.size)
        fondo.fill(BLANCO)
        for y in range(0, CANVAS.h, 20):
            for x in range(0, CANVAS.w, 20):
                fondo.fill((214, 218, 228), (x, y, 2, 2))
        return fondo

    def _crear_botones(self):
        b = self.botones = []
        # Panel izquierdo: rejilla de herramientas 2 x 4
        x0, y0 = 12, BARRA_SUP + 34
        for i, (t, nombre, _) in enumerate(HERRAMIENTAS):
            r = (x0 + (i % 2) * 72, y0 + (i // 2) * 72, 64, 64)
            b.append(Boton(r, nombre, ("herr", t), "herr", t, str(i + 1)))
        ya = y0 + 4 * 72 + 34
        for i, (nombre, acc, est) in enumerate([("Deshacer", "deshacer", "accion"),
                                                 ("Limpiar lienzo", "limpiar", "peligro"),
                                                 ("Guardar PNG", "guardar", "accion")]):
            b.append(Boton((12, ya + i * 42, 136, 34), nombre, (acc,), est))
        # Panel derecho
        xr = ANCHO - PANEL + 12
        self.cajas_color = [(pygame.Rect(xr + (i % 2) * 72, BARRA_SUP + 34 + (i // 2) * 46, 64, 38), c)
                            for i, c in enumerate(PALETA)]
        yg = BARRA_SUP + 34 + 5 * 46 + 52          # sección grosor
        self.y_grosor = yg
        b.append(Boton((xr, yg, 36, 36), "-", ("grosor", -1), "mini"))
        b.append(Boton((xr + 100, yg, 36, 36), "+", ("grosor", 1), "mini"))
        self.y_relleno = yg + 36 + 44 + 52
        b.append(Boton((xr, self.y_relleno, 136, 32), "Relleno", ("relleno",), "toggle"))

    # ------------------------------------------------------------------
    # Lógica de dibujo
    # ------------------------------------------------------------------
    def repintar(self):
        """Redibuja todas las figuras guardadas sobre la capa transparente."""
        self.lienzo.fill((0, 0, 0, 0))
        self.lienzo.set_clip(CANVAS)
        for f in self.figuras:
            pintar_figura(self.lienzo, f)
        self.lienzo.set_clip(None)

    def _punto_canvas(self, pos):
        return (min(max(pos[0], CANVAS.left), CANVAS.right - 1),
                min(max(pos[1], CANVAS.top), CANVAS.bottom - 1))

    def _nueva(self, puntos):
        return Figura(self.herramienta, puntos, self.colores[self.herramienta],
                      self.relleno, self.grosor)

    def _confirmar(self, fig):
        self.figuras.append(fig)
        self.lienzo.set_clip(CANVAS)
        pintar_figura(self.lienzo, fig)
        self.lienzo.set_clip(None)
        self.puntos, self.arrastrando = [], False

    def figura_en_curso(self, mouse):
        t = self.herramienta
        if not self.puntos:
            return None
        if t in ARRASTRE:
            return self._nueva([self.puntos[0], mouse])
        if t == "poligono":
            return self._nueva(self.puntos + [mouse])
        if t == "bezier":
            return self._nueva(self.puntos + [mouse] * (4 - len(self.puntos)))
        return None

    # ------------------------------------------------------------------
    # Eventos
    # ------------------------------------------------------------------
    def _accion_boton(self, accion):
        a = accion[0]
        if a == "herr":
            self.herramienta, self.puntos, self.arrastrando = accion[1], [], False
            self.mensaje = AYUDAS[accion[1]]
        elif a == "relleno":
            self.relleno = not self.relleno
        elif a == "grosor":
            self.grosor = min(max(self.grosor + accion[1], 1), 9)
        elif a == "deshacer":
            if self.figuras:
                self.figuras.pop()
                self.repintar()
        elif a == "limpiar":
            self.figuras, self.puntos, self.arrastrando = [], [], False
            self.repintar()
            self.mensaje = "Lienzo limpio"
        elif a == "guardar":
            salida = pygame.Surface(CANVAS.size)
            salida.fill(BLANCO)
            salida.blit(self.lienzo, (0, 0), CANVAS)
            pygame.image.save(salida, "lienzo.png")
            self.mensaje = "Lienzo guardado en lienzo.png"

    def _cerrar_poligono(self):
        if self.herramienta == "poligono" and len(self.puntos) >= 3:
            self._confirmar(self._nueva(self.puntos))

    def manejar_evento(self, e):
        if e.type == pygame.QUIT:
            self.corriendo = False
        elif e.type == pygame.KEYDOWN:
            self._tecla(e)
        elif e.type == pygame.MOUSEBUTTONDOWN:
            if e.button == 1:
                self._clic(e.pos)
            elif e.button == 3:
                self._cerrar_poligono()
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1 and self.arrastrando:
            p = self._punto_canvas(e.pos)
            if p != self.puntos[0]:
                self._confirmar(self._nueva([self.puntos[0], p]))
            else:
                self.puntos, self.arrastrando = [], False

    def _clic(self, pos):
        for b in self.botones:
            if b.rect.collidepoint(pos):
                return self._accion_boton(b.accion)
        for rect, color in self.cajas_color:
            if rect.collidepoint(pos):
                self.colores[self.herramienta] = color     # color por tipo de figura
                return
        if not CANVAS.collidepoint(pos):
            return
        t = self.herramienta
        if t in ARRASTRE:
            self.puntos, self.arrastrando = [pos], True
        elif t == "poligono":
            self.puntos.append(pos)
            self.mensaje = f"{len(self.puntos)} vértices · clic derecho o Enter para cerrar"
        elif t == "bezier":
            self.puntos.append(pos)
            if len(self.puntos) == 4:
                self._confirmar(self._nueva(self.puntos))
                self.mensaje = AYUDAS["bezier"]
            else:
                self.mensaje = f"Bézier: coloca el punto de control {len(self.puntos) + 1} de 4"

    def _tecla(self, e):
        for t, _, k in HERRAMIENTAS:
            if e.key == k:
                return self._accion_boton(("herr", t))
        if e.key == pygame.K_f:
            self._accion_boton(("relleno",))
        elif e.key == pygame.K_c:
            self._accion_boton(("limpiar",))
        elif e.key == pygame.K_z:
            self._accion_boton(("deshacer",))
        elif e.key == pygame.K_s:
            self._accion_boton(("guardar",))
        elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._cerrar_poligono()
        elif e.key == pygame.K_ESCAPE:
            self.puntos, self.arrastrando = [], False
        elif e.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self._accion_boton(("grosor", 1))
        elif e.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self._accion_boton(("grosor", -1))

    # ------------------------------------------------------------------
    # Renderizado
    # ------------------------------------------------------------------
    def texto(self, txt, pos, fuente, color=TXT, centro=False, derecha=False):
        s = fuente.render(txt, True, color)
        r = s.get_rect()
        if centro:
            r.center = pos
        elif derecha:
            r.midright = pos
        else:
            r.topleft = pos
        self.pantalla.blit(s, r)
        return r

    def _es_activo(self, b):
        return (b.accion[0] == "herr" and b.accion[1] == self.herramienta) or \
               (b.accion[0] == "relleno" and self.relleno)

    def _dibujar_boton(self, b, hover):
        pan, r = self.pantalla, b.rect
        activo = b.estilo == "herr" and self._es_activo(b)
        if b.estilo == "toggle":
            return self._dibujar_toggle(b, hover)
        if activo:
            fondo = ACENTO_HOV if hover else ACENTO
        elif b.estilo == "peligro":
            fondo = PELIGRO_HOV if hover else PELIGRO
        else:
            fondo = BTN_HOV if hover else BTN
        rect_redondeado(pan, r.move(0, 2), 10, SOMBRA)          # sombra suave
        rect_redondeado(pan, r, 10, fondo)
        col_txt = BLANCO if activo else TXT
        if b.estilo == "herr":
            pintar_icono(pan, b.tipo, r.centerx, r.y + 26, col_txt if activo else (200, 205, 228))
            self.texto(b.etiqueta, (r.centerx, r.bottom - 11), self.f_peq, col_txt, centro=True)
            self.texto(b.atajo, (r.x + 7, r.y + 4), self.f_peq,
                       (200, 200, 255) if activo else TXT_MUT)
        else:
            f = self.f_tit if b.estilo == "mini" else self.f_norm
            self.texto(b.etiqueta, r.center, f, col_txt, centro=True)

    def _dibujar_toggle(self, b, hover):
        r = b.rect
        self.texto("Activado" if self.relleno else "Desactivado", (r.x + 2, r.centery - 8),
                   self.f_norm, TXT if self.relleno else TXT_MUT)
        pill = pygame.Rect(r.right - 48, r.centery - 12, 48, 24)
        base = ACENTO if self.relleno else (84, 89, 110)
        rect_redondeado(self.pantalla, pill, 12, ACENTO_HOV if (hover and self.relleno) else base)
        kx = pill.right - 13 if self.relleno else pill.x + 13
        circulo_relleno(self.pantalla, kx, pill.centery, 9, BLANCO)

    def _seccion(self, titulo, x, y):
        self.texto(titulo, (x, y), self.f_sec, TXT_MUT)
        self.pantalla.fill(LINEA, (x, y + 17, 136, 1))

    def dibujar_paneles(self, mouse):
        pan = self.pantalla
        xr = ANCHO - PANEL + 12
        # Fondos de panel y barras
        pan.fill(PANEL_C, (0, BARRA_SUP, PANEL, ALTO - BARRA_SUP - BARRA_INF))
        pan.fill(PANEL_C, (ANCHO - PANEL, BARRA_SUP, PANEL, ALTO - BARRA_SUP - BARRA_INF))
        pan.fill(LINEA, (PANEL - 1, BARRA_SUP, 1, ALTO - BARRA_SUP - BARRA_INF))
        pan.fill(LINEA, (ANCHO - PANEL, BARRA_SUP, 1, ALTO - BARRA_SUP - BARRA_INF))
        # Secciones
        self._seccion("FIGURAS", 12, BARRA_SUP + 10)
        self._seccion("ACCIONES", 12, BARRA_SUP + 34 + 4 * 72 + 10)
        self._seccion("COLOR", xr, BARRA_SUP + 10)
        self._seccion("GROSOR", xr, self.y_grosor - 24)
        self._seccion("RELLENO", xr, self.y_relleno - 24)
        # Atajos
        yk = BARRA_SUP + 34 + 4 * 72 + 34 + 3 * 42 + 12
        for i, linea in enumerate(["F  relleno     Z  deshacer", "C  limpiar    S  guardar",
                                   "+/-  grosor    Esc  cancelar"]):
            self.texto(linea, (14, yk + i * 17), self.f_peq, TXT_MUT)
        # Paleta
        actual = self.colores[self.herramienta]
        for rect, color in self.cajas_color:
            rect_redondeado(pan, rect.move(0, 2), 8, SOMBRA)
            borde_redondeado(pan, rect, 8, color, (80, 85, 105))
            if color == actual:
                borde_redondeado(pan, rect.inflate(8, 8), 11, PANEL_C, ACENTO_HOV)
                rect_redondeado(pan, rect, 8, color)
        self.texto(f"para: {TIPOS[self.herramienta]}", (xr, BARRA_SUP + 34 + 5 * 46 - 2),
                   self.f_peq, TXT_MUT)
        # Grosor: valor y muestra del trazo
        yg = self.y_grosor
        self.texto(f"{self.grosor} px", (xr + 68, yg + 18), self.f_norm, TXT, centro=True)
        rect_redondeado(pan, (xr, yg + 44, 136, 26), 8, (120, 126, 146))
        pan.set_clip((xr, yg + 44, 136, 26))
        pintar_pixeles(pan, alg.bresenham_linea(xr + 14, yg + 57, xr + 122, yg + 57),
                       actual, self.grosor)
        pan.set_clip(None)
        # Botones
        for b in self.botones:
            self._dibujar_boton(b, b.rect.collidepoint(mouse))

    def dibujar_barras(self, mouse):
        pan = self.pantalla
        # Barra superior
        pan.fill(BARRA_C, (0, 0, ANCHO, BARRA_SUP))
        pan.fill(LINEA, (0, BARRA_SUP - 1, ANCHO, 1))
        rect_redondeado(pan, (14, 8, 28, 28), 8, ACENTO)
        pintar_icono(pan, "bezier", 28, 22, BLANCO, s=8)
        self.texto("Graficador 2D", (52, 8), self.f_tit, TXT)
        self.texto("Computación Gráfica · rasterización manual", (206, 15), self.f_peq, TXT_MUT)
        nombre = TIPOS[self.herramienta]
        w = self.f_norm.size(nombre)[0] + 28
        chip = pygame.Rect(ANCHO - w - 14, 9, w, 26)
        rect_redondeado(pan, chip, 13, (50, 54, 90))
        self.texto(nombre, chip.center, self.f_norm, (200, 203, 255), centro=True)
        # Barra inferior
        pan.fill(BARRA_C, (0, ALTO - BARRA_INF, ANCHO, BARRA_INF))
        pan.fill(LINEA, (0, ALTO - BARRA_INF, ANCHO, 1))
        cx, cy = mouse[0] - CANVAS.x, mouse[1] - CANVAS.y
        self.texto(f"X: {cx:>3}   Y: {cy:>3}", (14, ALTO - BARRA_INF + 7), self.f_peq, TXT)
        self.texto(self.mensaje, (170, ALTO - BARRA_INF + 7), self.f_peq, TXT_MUT)
        self.texto(f"Figuras: {len(self.figuras)}   ·   {CANVAS.w}x{CANVAS.h} px",
                   (ANCHO - 14, ALTO - BARRA_INF // 2), self.f_peq, TXT_MUT, derecha=True)

    def _cursor(self, real):
        deseado = pygame.SYSTEM_CURSOR_CROSSHAIR if CANVAS.collidepoint(real) \
            else pygame.SYSTEM_CURSOR_ARROW
        if deseado != self.cursor_actual:
            try:
                pygame.mouse.set_cursor(deseado)
            except Exception:
                pass
            self.cursor_actual = deseado

    def dibujar(self):
        pan = self.pantalla
        real = pygame.mouse.get_pos()
        mouse = self._punto_canvas(real)
        pan.fill(BG)
        # Sombra y marco del lienzo
        rect_redondeado(pan, CANVAS.inflate(6, 6).move(0, 3), 8, SOMBRA)
        rect_redondeado(pan, CANVAS.inflate(2, 2), 3, LINEA)
        # Contenido del lienzo
        pan.set_clip(CANVAS)
        pan.blit(self.fondo, CANVAS.topleft)
        pan.blit(self.lienzo, (0, 0))
        fig = self.figura_en_curso(mouse)
        if fig:
            pintar_figura(pan, fig)
            if self.herramienta == "bezier":               # polígono de control
                pintar_pixeles(pan, alg.poligono(fig.puntos, cerrado=False)[::4], (140, 146, 170))
        if self.herramienta in ("bezier", "poligono"):      # puntos clicados
            for p in self.puntos:
                pan.fill(BLANCO, (p[0] - 4, p[1] - 4, 9, 9))
                pan.fill(ACENTO, (p[0] - 3, p[1] - 3, 7, 7))
        pan.set_clip(None)
        self.dibujar_paneles(real)
        self.dibujar_barras(mouse)
        self._cursor(real)
        pygame.display.flip()

    def ejecutar(self):
        while self.corriendo:
            for e in pygame.event.get():
                self.manejar_evento(e)
            self.dibujar()
            self.reloj.tick(60)
        pygame.quit()
