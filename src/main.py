
import pyxel
import pyxel
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


WIDTH = 256
HEIGHT = 240
FPS = 30
TILE_SIZE = 16

TILE_SPRITES = {
    0: (8, 8),  # Grass
    1: (16, 8),  # Water
    2: (16, 0),  # Mountain
    3: (24, 8),   # Forest
    4: (8, 0),  # Road
    5: (0, 8),   # Settlement
    6: (24, 0),  # Bridge
}

TILE_WALKABLE = {
    0: True,   # Grass
    1: False,  # Water
    2: False,  # Mountain
    3: True,   # Forest
    4: True,   # Road
    5: True,   # Settlement
    6: True,   # Bridge
}

world_map = [
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    [2, 0, 0, 3, 3, 0, 0, 0, 3, 0, 0, 3, 3, 0, 0, 6],
    [2, 0, 0, 0, 3, 0, 0, 4, 4, 4, 0, 0, 3, 0, 0, 2],
    [2, 4, 4, 4, 4, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 2],
    [2, 0, 0, 0, 0, 0, 0, 3, 3, 0, 0, 0, 0, 0, 0, 2],
    [2, 0, 1, 1, 0, 3, 0, 3, 0, 0, 1, 1, 0, 3, 0, 2],
    [2, 0, 1, 1, 0, 3, 0, 0, 3, 0, 6, 6, 0, 3, 0, 2],
    [2, 0, 6, 6, 0, 3, 0, 5, 5, 0, 1, 1, 0, 3, 0, 2],
    [2, 0, 1, 1, 0, 3, 0, 3, 5, 0, 1, 1, 0, 3, 0, 2],
    [2, 0, 0, 0, 0, 0, 0, 3, 3, 5, 0, 0, 0, 0, 0, 2],
    [2, 0, 0, 3, 3, 0, 0, 0, 3, 0, 0, 3, 3, 0, 0, 2],
    [6, 0, 0, 0, 3, 0, 0, 4, 4, 4, 0, 0, 3, 0, 0, 2],
    [2, 4, 4, 4, 4, 4, 4, 4, 3, 4, 4, 4, 4, 4, 4, 2],
    [2, 0, 0, 3, 3, 0, 0, 0, 3, 0, 0, 3, 3, 0, 0, 2],
    [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
]

player_x = 1
player_y = 3

def can_move(x, y):
    if x < 0 or x >= len(world_map[0]):
        return False

    if y < 0 or y >= len(world_map):
        return False

    tile = world_map[y][x]

    return TILE_WALKABLE[tile]

def move_player(dx, dy):
    global player_x, player_y

    new_x = player_x + dx
    new_y = player_y + dy

    if can_move(new_x, new_y):
        player_x = new_x
        player_y = new_y

def update():

    if pyxel.btnp(pyxel.KEY_LEFT, hold=8, repeat=4):
        move_player(-1, 0)

    elif pyxel.btnp(pyxel.KEY_RIGHT, hold=8, repeat=4):
        move_player(1, 0)

    elif pyxel.btnp(pyxel.KEY_UP, hold=8, repeat=4):
        move_player(0, -1)

    elif pyxel.btnp(pyxel.KEY_DOWN, hold=8, repeat=4):
        move_player(0, 1)

def draw_map():
    for y, row in enumerate(world_map):
        for x, tile in enumerate(row):

            u, v = TILE_SPRITES[tile]

            pyxel.blt(
                x * TILE_SIZE,
                y * TILE_SIZE,
                0,
                u,
                v,
                TILE_SIZE,
                TILE_SIZE
            )


def draw():
    pyxel.cls(0)

    draw_map()

    pyxel.rect(
        player_x * TILE_SIZE,
        player_y * TILE_SIZE,
        TILE_SIZE,
        TILE_SIZE,
        4
    )


pyxel.init(WIDTH, HEIGHT, title="Dungeon Crawl Game", fps=FPS)
pyxel.load(str(BASE_DIR / "assets" / "game.pyxres"))
pyxel.run(update, draw)