"""Taller 6 - Computación Gráfica: Figura 1 (robot) y Figura 2 (torre con casa)
Solo se usan primitivas gráficas: líneas, rectángulos, polígonos, círculos y arcos.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

K = "black"

# ---------- Primitivas ----------
def linea(ax, pts, lw=1.8):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=K, lw=lw, solid_capstyle="round")

def rect(ax, x0, y0, x1, y1, lw=1.8):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=K, lw=lw))

def circ(ax, cx, cy, r, lw=1.8):
    ax.add_patch(Circle((cx, cy), r, fill=False, ec=K, lw=lw))

def poli(ax, pts, lw=1.8):
    ax.add_patch(Polygon(pts, closed=True, fill=False, ec=K, lw=lw, joinstyle="round"))

def arco(ax, cx, cy, r, a0, a1, lw=1.8):
    t = np.radians(np.linspace(a0, a1, 40))
    ax.plot(cx + r * np.cos(t), cy + r * np.sin(t), color=K, lw=lw)

def lienzo(titulo, w=10, h=14.5):
    fig, ax = plt.subplots(figsize=(6, 6 * h / w))
    ax.set_xlim(0, w); ax.set_ylim(0, h)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, y=0.0, fontsize=11)
    return fig, ax

# ---------- FIGURA 1: ROBOT ----------
def robot():
    fig, ax = lienzo("Figura 1 - Robot")
    # antena
    circ(ax, 5, 13.7, 0.3)
    rect(ax, 4.9, 12.8, 5.1, 13.4)
    # cabeza
    rect(ax, 3.4, 11.0, 6.6, 12.8)
    for cx in (4.2, 5.8):                      
        circ(ax, cx, 12.0, 0.38)
        arco(ax, cx, 1 1.95, 0.15, 20, 160)
    rect(ax, 4.4, 11.25, 5.6, 11.6)            
    for x in (4.7, 5.0, 5.3):
        linea(ax, [(x, 11.25), (x, 11.6)], 1.2)
    # cuello
    rect(ax, 4.6, 10.7, 5.4, 11.0)
    # cuerpo
    rect(ax, 3.0, 5.2, 7.0, 10.7)
    rect(ax, 3.5, 8.5, 6.5, 9.6)               
    for i in range(4):                       
        x = 3.85 + i * 0.77
        poli(ax, [(x - 0.25, 8.75), (x + 0.25, 8.75), (x, 9.3)], 1.4)
    for x in (4.3, 5.0, 5.7):                   # 3 botones
        circ(ax, x, 6.5, 0.17, 1.4)
    # piernas y pies
    for s in (1, -1):
        f = (lambda x: x) if s == 1 else (lambda x: 10 - x)
        rect(ax, f(3.7), 3.4, f(4.3), 5.2)
        poli(ax, [(f(2.5), 2.6), (f(4.3), 2.6), (f(4.3), 3.4), (f(3.7), 3.4)])
    # brazos (izq. y derecho por simetría)
    for s in (1, -1):
        f = (lambda x: x) if s == 1 else (lambda x: 10 - x)
        circ(ax, f(1.8), 9.4, 0.45)             
        circ(ax, f(1.8), 9.4, 0.2, 1.4)
        rect(ax, f(2.25), 9.3, f(3.0), 9.5)    
        rect(ax, f(1.5), 6.6, f(2.1), 8.9)     
        rect(ax, f(1.65), 6.8, f(1.95), 8.7, 1.2)
        circ(ax, f(1.8), 6.35, 0.22)       
        linea(ax, [(f(1.3), 6.0), (f(1.3), 5.4), (f(1.6), 5.4)])   # pinz
        linea(ax, [(f(2.3), 6.0), (f(2.3), 5.4), (f(2.0), 5.4)])
        linea(ax, [(f(1.3), 6.0), (f(2.3), 6.0)])
    return fig

# ---------- FIGURA 2: TORRE + CASA ----------
def ventana(ax, xi, xf, y0, y1, incl):
    poli(ax, [(xi, y0), (xf, y0 - incl), (xf, y1 - incl), (xi, y1)], 1.4)

def torre():
    fig, ax = lienzo("Figura 2 - Torre y casa")
    # suelo
    linea(ax, [(0.0, 0.5), (9.9, 0.5)])
    # cuerpo de la torre
    linea(ax, [(4.2, 10.5), (3.85, 0.5)])      
    linea(ax, [(8.1, 10.6), (9.5, 0.5)])        
    linea(ax, [(6.2, 10.1), (6.2, 0.5)])       
    # techo (pirámide + alero)
    apice = (6.2, 14.0)
    poli(ax, [(4.2, 10.9), (6.2, 10.3), (8.1, 11.0), (6.2, 11.5)])
    linea(ax, [(4.2, 10.9), (4.2, 10.5), (6.2, 9.95), (8.1, 10.6), (8.1, 11.0)])
    linea(ax, [(6.2, 10.3), (6.2, 9.95)])
    linea(ax, [apice, (4.2, 10.9)])
    linea(ax, [apice, (6.2, 10.3)])
    linea(ax, [apice, (8.1, 11.0)])
    linea(ax, [apice, (6.2, 11.5)], 1.0)
    # ventanas (cara izquierda y derecha)
    for (y0, y1) in [(8.4, 9.7), (6.5, 7.6), (4.6, 5.6)]:
        d = 0.15 + 0.03 * (9.7 - y1)
        ventana(ax, 5.0 + (9.7 - y1) * -0.03, 5.5 + (9.7 - y1) * -0.03, y0, y1, 0.0)
    for (y0, y1) in [(8.3, 9.5), (6.4, 7.5), (4.5, 5.5), (2.2, 3.2)]:
        k = (9.5 - y1) * 0.08
        ventana(ax, 6.8 + k, 7.4 + k, y0 + 0.2, y1 + 0.2, 0.15)
    # casa
    rect(ax, 0.3, 0.5, 2.0, 2.8)                
    poli(ax, [(0.3, 2.8), (1.15, 3.7), (2.0, 2.8)])  
    poli(ax, [(1.15, 3.7), (3.9, 3.7), (4.9, 2.8), (2.0, 2.8)])  
    linea(ax, [(2.0, 2.8), (2.0, 0.5)])
    linea(ax, [(4.9, 2.8), (4.9, 1.2)], 1.0)
    return fig

if __name__ == "__main__":
    f1 = robot();  f1.savefig("figura1_robot.png", dpi=150, bbox_inches="tight")
    f2 = torre();  f2.savefig("figura2_torre.png", dpi=150, bbox_inches="tight")
    plt.show()