import pyxel
import json
import textwrap
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


WIDTH = 256
HEIGHT = 240
FPS = 30
TILE_SIZE = 16

STATE_EXPLORATION = "exploration"
STATE_DIALOGUE = "dialogue"

DIALOGUE_HEIGHT = 72
DIALOGUE_MARGIN = 4

game_state = STATE_EXPLORATION

active_dialogue = None
dialogue_progress = 0

TILESETS = {
    "overworld": {
        0: {"sprite": (0, 48, 0),  "walkable": True}, # Grass
        1: {"sprite": (0, 32, 0),  "walkable": False}, # Water
        2: {"sprite": (0, 64, 0),  "walkable": False}, # Mountain
        3: {"sprite": (0, 96, 0),  "walkable": True}, # Forest
        4: {"sprite": (0, 16, 0),  "walkable": True}, # Road
        5: {"sprite": (0, 112, 0), "walkable": True}, # Settlement
        6: {"sprite": (0, 80, 0),  "walkable": True}, # Bridge
    },

    "town": {
        0: {"sprite": (1, 0, 0),  "walkable": True}, # sparse grass ground
        1: {"sprite": (1, 16, 48), "walkable": True}, # ground
        2: {"sprite": (1, 32, 32), "walkable": False}, # floor-wall
        3: {"sprite": (1, 32, 48), "walkable": False}, # wall
        4: {"sprite": (1, 32, 16), "walkable": False}, # window
        5: {"sprite": (1, 48, 32), "walkable": True}, # door-floor
        6: {"sprite": (1, 48, 16), "walkable": False}, # door-upper
        7: {"sprite": (1, 0, 16), "walkable": False}, # roof-upper
        8: {"sprite": (1, 0, 48), "walkable": False}, # roof-middle
        9: {"sprite": (1, 16, 16), "walkable": False}, # door-low
        10: {"sprite": (1, 0, 32), "walkable": False}, # special-german-roof
    },

    "town_side": {
    0: {"sprite": (1, 48, 48),  "walkable": False},  # Sky
    1: {"sprite": (1, 48, 64), "walkable": True},   # Street
    2: {"sprite": (1, 0, 80), "walkable": False},  # Ground
    3: {"sprite": (1, 32, 16), "walkable": False},  # Facade
    4: {"sprite": (1, 48, 32), "walkable": True},   # Door
},
}

PLAYER_SPRITES = {
    "mounted": {
        "down":  [(0, 0), (0, 16)],
        "left":  [(0, 0), (0, 16)],
        "right": [(0, 32), (0, 48)],
        "up":    [(0, 32), (0, 48)],
    },

    "on_foot": {
        "down":  [(0, 0), (0, 16)],
        "left":  [(0, 0), (0, 16)],
        "right": [(0, 32), (0, 48)],
        "up":    [(0, 32), (0, 48)],
    },

    "side_view": {
    "left":  [(16, 64), (32, 64)],
    "right": [(48, 64), (64, 64)],
    },
}

DIRECTIONS = {
    "left":  (-1, 0),
    "right": (1, 0),
    "up":    (0, -1),
    "down":  (0, 1),
}

def load_map(map_id):
    map_path = BASE_DIR / "data" / "maps" / f"{map_id}.json"

    with open(map_path, "r", encoding="utf-8") as file:
        return json.load(file)

current_map = load_map("overworld")

world_map = current_map["tiles"]

player_x = current_map["spawn"]["x"]
player_y = current_map["spawn"]["y"]

camera_x = 0
camera_y = 0

player_pixel_x = player_x * TILE_SIZE
player_pixel_y = player_y * TILE_SIZE

MOVE_SPEED = 2

player_direction = "down"

def get_tile_data(x, y):
    tile = world_map[y][x]

    tileset = TILESETS[current_map["tileset"]]

    return tileset[tile]

def get_npc_at(x, y):
    for npc in current_map.get("npcs", []):

        if npc["x"] == x and npc["y"] == y:
            return npc

    return None

def get_facing_tile():
    dx, dy = DIRECTIONS[player_direction]

    return player_x + dx, player_y + dy

def start_dialogue(npc):
    global game_state, active_dialogue, dialogue_progress

    active_dialogue = {
        "speaker": npc["name"],
        "text": npc["dialogue"]
    }

    dialogue_progress = 0

    game_state = STATE_DIALOGUE

def end_dialogue():
    global game_state, active_dialogue, dialogue_progress

    active_dialogue = None
    dialogue_progress = 0

    game_state = STATE_EXPLORATION

def interact():
    x, y = get_facing_tile()

    npc = get_npc_at(x, y)

    if npc is None and is_side_view():
        npc = get_npc_at(player_x, player_y)

    if npc is not None:
        start_dialogue(npc)

def is_side_view():
    return current_map.get("perspective", "top_down") == "side_view"

def can_move(x, y):
    if x < 0 or x >= len(world_map[0]):
        return False

    if y < 0 or y >= len(world_map):
        return False

    if not get_tile_data(x, y)["walkable"]:
        return False

    npc = get_npc_at(x, y)

    if npc is not None and npc["solid"]:
        return False

    return True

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

def change_map(map_id, spawn_x, spawn_y):
    global player_direction
    global current_map, world_map
    global player_x, player_y
    global player_pixel_x, player_pixel_y

    current_map = load_map(map_id)
    world_map = current_map["tiles"]
    if is_side_view():
        player_direction = "right"

    player_x = spawn_x
    player_y = spawn_y

    player_pixel_x = player_x * TILE_SIZE
    player_pixel_y = player_y * TILE_SIZE

    update_camera()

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

def check_transition():
    for transition in current_map.get("transitions", []):

        if (
            player_x == transition["x"]
            and player_y == transition["y"]
        ):
            change_map(
                transition["target_map"],
                transition["target_x"],
                transition["target_y"]
            )

            return True

    return False

def update_exploration():
    if not is_moving():

        if pyxel.btnp(pyxel.KEY_Z):
            interact()
            return

        if pyxel.btn(pyxel.KEY_LEFT):
            move_player(-1, 0)

        elif pyxel.btn(pyxel.KEY_RIGHT):
            move_player(1, 0)

        elif not is_side_view():

            if pyxel.btn(pyxel.KEY_UP):
                move_player(0, -1)

            elif pyxel.btn(pyxel.KEY_DOWN):
                move_player(0, 1)

    was_moving = is_moving()

    update_player_animation()

    if was_moving and not is_moving():
        if check_transition():
            return

    update_camera()

def update_dialogue():
    global dialogue_progress

    text = active_dialogue["text"]

    if pyxel.btnp(pyxel.KEY_Z):

        if dialogue_progress < len(text):
            dialogue_progress = len(text)

        else:
            end_dialogue()

        return

    dialogue_progress = min(
        dialogue_progress + 1,
        len(text)
    )

def update():
    if game_state == STATE_EXPLORATION:
        update_exploration()
    elif game_state == STATE_DIALOGUE:
        update_dialogue()

def draw_player():
    frame = 0

    if is_moving():
        frame = (pyxel.frame_count // 4) % 2

    direction = player_direction

    if is_side_view():
        player_style = "side_view"
        sprite_height = 32

        if direction not in ("left", "right"):
            direction = "right"

    elif current_map["type"] == "overworld":
        player_style = "mounted"
        sprite_height = 16

    else:
        player_style = "on_foot"
        sprite_height = 16

    u, v = PLAYER_SPRITES[player_style][direction][frame]

    draw_x = player_pixel_x
    draw_y = player_pixel_y - (sprite_height - TILE_SIZE)

    pyxel.blt(
        draw_x - camera_x,
        draw_y - camera_y,
        0,
        u,
        v,
        TILE_SIZE,
        sprite_height,
        0
    )

def draw_npcs():
    for npc in current_map.get("npcs", []):

        bank, u, v = npc["sprite"]

        sprite_width = npc.get("width", TILE_SIZE)
        sprite_height = npc.get("height", TILE_SIZE)

        draw_x = npc["x"] * TILE_SIZE
        draw_y = npc["y"] * TILE_SIZE - (sprite_height - TILE_SIZE)

        pyxel.blt(
            draw_x - camera_x,
            draw_y - camera_y,
            bank,
            u,
            v,
            sprite_width,
            sprite_height,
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

            tile_data = get_tile_data(x, y)
            bank, u, v = tile_data["sprite"]

            pyxel.blt(
                x * TILE_SIZE - camera_x,
                y * TILE_SIZE - camera_y,
                bank,
                u,
                v,
                TILE_SIZE,
                TILE_SIZE
            )


def draw_debug():
    pyxel.rect(0, 0, WIDTH, 24, 0)

    pyxel.text(4, 4, current_map["name"], 7)

    pyxel.text(
        4, 14,
        f"POS: {player_x}, {player_y} | CAM: {camera_x}, {camera_y}",
        7
    )

def draw_dialogue():
    if active_dialogue is None:
        return

    x = DIALOGUE_MARGIN
    y = HEIGHT - DIALOGUE_HEIGHT - DIALOGUE_MARGIN

    width = WIDTH - DIALOGUE_MARGIN * 2

    pyxel.rect(x, y, width, DIALOGUE_HEIGHT, 0)
    pyxel.rectb(x, y, width, DIALOGUE_HEIGHT, 7)

    pyxel.text(
        x + 8,
        y + 8,
        active_dialogue["speaker"],
        10
    )

    lines = textwrap.wrap(
        active_dialogue["text"],
        width=40
    )

    remaining = dialogue_progress

    for i, line in enumerate(lines):

        visible_line = line[:max(0, remaining)]

        pyxel.text(
            x + 8,
            y + 24 + i * 9,
            visible_line,
            7
        )

        remaining -= len(line) + 1

    if dialogue_progress >= len(active_dialogue["text"]):
        pyxel.text(WIDTH - 20, HEIGHT - 16, "Z", 7)

def draw():
    pyxel.cls(0)

    draw_map()
    draw_npcs()
    draw_player()
    draw_debug()

    if game_state == STATE_DIALOGUE:
        draw_dialogue()


pyxel.init(WIDTH, HEIGHT, title="Dungeon Crawl Game", fps=FPS)
pyxel.load(str(BASE_DIR / "assets" / "game.pyxres"))
pyxel.run(update, draw)