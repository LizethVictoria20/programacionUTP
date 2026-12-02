"""Constantes globales del juego MAREN: Hilos de Ceniza."""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LEVEL_DIR = os.path.join(BASE_DIR, "niveles")

W, H = 960, 540
FPS = 60
TILE = 40

# Física
GRAVITY = 0.6
MAX_FALL = 15
PLAYER_SPEED = 4.3
JUMP_V = -12.4
DASH_SPEED = 11.5
DASH_FRAMES = 10
DASH_CD = 38

LEVEL_FILES = ["nivel1.json", "nivel2.json", "nivel3.json"]

WHITE = (240, 240, 250)
GOLD = (240, 200, 90)
RED = (210, 50, 70)
CYAN = (120, 220, 240)
SILK = (225, 232, 255)

