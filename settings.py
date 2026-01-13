import pygame as pg

# Init here so fonts/colors are safe on import
pg.init()
pg.font.init()

# -----------------------------
# WINDOW / TIMING
# -----------------------------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "ChronoQuest: Fractures in Time"

# -----------------------------
# COLORS (UI palette)
# -----------------------------
BG = (10, 12, 18)
PANEL = (18, 22, 32)
PANEL_2 = (22, 28, 40)
BORDER = (40, 52, 78)

TEXT = (235, 240, 255)
TEXT_MUTED = (160, 175, 205)

ACCENT = (106, 170, 255)
ACCENT_2 = (255, 180, 90)
SUCCESS = (88, 220, 140)
DANGER = (255, 90, 120)

SHADOW = (0, 0, 0)

# Gameplay colors
PLAYER = (106, 170, 255)
NPC = (255, 90, 120)

# -----------------------------
# UI SIZING
# -----------------------------
PAD = 16
RADIUS = 14
BTN_H = 54
HUD_H = 64

# -----------------------------
# FONTS
# -----------------------------
FONT_XL = pg.font.Font(None, 72)
FONT_LG = pg.font.Font(None, 44)
FONT_MD = pg.font.Font(None, 28)
FONT_SM = pg.font.Font(None, 22)

# -----------------------------
# GAME STATES
# -----------------------------
TITLE_STATE = 0
ERA_SELECTION = 1
GAMEPLAY = 2
PUZZLE = 3
WIN = 4