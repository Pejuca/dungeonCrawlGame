import pyxel
import pyxel
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


WIDTH = 256
HEIGHT = 240
FPS = 30
TILE_SIZE = 16

TILE_SPRITES = {
    0: (48, 0),  # Grass
    1: (32, 0),  # Water
    2: (64, 0),  # Mountain
    3: (96, 0),   # Forest
    4: (16, 0),  # Road
    5: (112, 0),   # Settlement
    6: (80, 0),  # Bridge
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

PLAYER_SPRITES = {
    "down":  [(0, 0), (0, 16)],
    "left":  [(0, 0), (0, 16)],
    "right": [(0, 32), (0, 48)],
    "up":    [(0, 32), (0, 48)],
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

# world_map = [row * 3 for row in world_map] * 3

player_x = 1
player_y = 3

camera_x = 0
camera_y = 0

player_pixel_x = player_x * TILE_SIZE
player_pixel_y = player_y * TILE_SIZE

MOVE_SPEED = 2

player_direction = "down"

def can_move(x, y):
    if x < 0 or x >= len(world_map[0]):
        return False

    if y < 0 or y >= len(world_map):
        return False

    tile = world_map[y][x]

    return TILE_WALKABLE[tile]

def is_moving():
    return (
        player_pixel_x != player_x * TILE_SIZE
        or player_pixel_y != player_y * TILE_SIZE
    )

def update_player_animation():
    global player_pixel_x, player_pixel_y

    target_x = player_x * TILE_SIZE
    target_y = player_y * TILE_SIZE

    if player_pixel_x < target_x:
        player_pixel_x = min(player_pixel_x + MOVE_SPEED, target_x)

    elif player_pixel_x > target_x:
        player_pixel_x = max(player_pixel_x - MOVE_SPEED, target_x)

    if player_pixel_y < target_y:
        player_pixel_y = min(player_pixel_y + MOVE_SPEED, target_y)

    elif player_pixel_y > target_y:
        player_pixel_y = max(player_pixel_y - MOVE_SPEED, target_y)

def update_camera():
    global camera_x, camera_y

    map_width = len(world_map[0]) * TILE_SIZE
    map_height = len(world_map) * TILE_SIZE

    camera_x = player_pixel_x + TILE_SIZE // 2 - WIDTH // 2
    camera_y = player_pixel_y + TILE_SIZE // 2 - HEIGHT // 2

    max_camera_x = max(0, map_width - WIDTH)
    max_camera_y = max(0, map_height - HEIGHT)

    camera_x = max(0, min(camera_x, max_camera_x))
    camera_y = max(0, min(camera_y, max_camera_y))

def move_player(dx, dy):
    global player_x, player_y, player_direction

    if dx == -1:
        player_direction = "left"

    elif dx == 1:
        player_direction = "right"

    elif dy == -1:
        player_direction = "up"

    elif dy == 1:
        player_direction = "down"

    new_x = player_x + dx
    new_y = player_y + dy

    if can_move(new_x, new_y):
        player_x = new_x
        player_y = new_y

def update():
    if not is_moving():

        if pyxel.btn(pyxel.KEY_LEFT):
            move_player(-1, 0)

        elif pyxel.btn(pyxel.KEY_RIGHT):
            move_player(1, 0)

        elif pyxel.btn(pyxel.KEY_UP):
            move_player(0, -1)

        elif pyxel.btn(pyxel.KEY_DOWN):
            move_player(0, 1)

    update_player_animation()
    update_camera()

def draw_player():
    frame = 0

    if is_moving():
        frame = (pyxel.frame_count // 4) % 2

    u, v = PLAYER_SPRITES[player_direction][frame]

    pyxel.blt(
        player_pixel_x - camera_x,
        player_pixel_y - camera_y,
        0,
        u,
        v,
        TILE_SIZE,
        TILE_SIZE,
        0
    )

def draw_map():
    start_x = camera_x // TILE_SIZE
    start_y = camera_y // TILE_SIZE

    end_x = min(
        len(world_map[0]),
        (camera_x + WIDTH + TILE_SIZE - 1) // TILE_SIZE
    )

    end_y = min(
        len(world_map),
        (camera_y + HEIGHT + TILE_SIZE - 1) // TILE_SIZE
    )

    for y in range(start_y, end_y):
        for x in range(start_x, end_x):

            tile = world_map[y][x]
            u, v = TILE_SPRITES[tile]

            pyxel.blt(
                x * TILE_SIZE - camera_x,
                y * TILE_SIZE - camera_y,
                0,
                u,
                v,
                TILE_SIZE,
                TILE_SIZE
            )

def draw():
    pyxel.cls(0)

    draw_map()
    draw_player()


pyxel.init(WIDTH, HEIGHT, title="Dungeon Crawl Game", fps=FPS)
pyxel.load(str(BASE_DIR / "assets" / "game.pyxres"))
pyxel.run(update, draw)