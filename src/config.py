from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

WIDTH = 256
HEIGHT = 240
FPS = 30
TILE_SIZE = 16
MOVE_SPEED = 2

STATE_EXPLORATION = "exploration"
STATE_DIALOGUE = "dialogue"
STATE_RECRUITMENT = "recruitment"

DIALOGUE_HEIGHT = 72
DIALOGUE_MARGIN = 4

DIRECTIONS = {
    "left":  (-1, 0),
    "right": (1, 0),
    "up":    (0, -1),
    "down":  (0, 1),
}

STATE_ENCOUNTER = "encounter"
STATE_COMBAT = "combat"