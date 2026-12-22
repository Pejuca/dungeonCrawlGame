import pyxel

from config import (
    BASE_DIR,
    WIDTH,
    HEIGHT,
    FPS,
    TILE_SIZE,
    MOVE_SPEED,
    STATE_EXPLORATION,
    STATE_DIALOGUE,
    STATE_RECRUITMENT,
    DIALOGUE_HEIGHT,
    DIALOGUE_MARGIN,
    DIRECTIONS,
)
from sprites import TILESETS, PLAYER_SPRITES
from world import (
    load_map,
    get_tile_data,
    get_npc_at,
    is_side_view,
    can_move,
)
from dialogue import Dialogue
from character import Character
from party import Party

debug_enabled = True

knight = Character("Knight", "knight")

party = Party(
    knight
)

pending_recruit = None

game_state = STATE_EXPLORATION

dialogue = Dialogue()

current_map = load_map("overworld")

world_map = current_map["tiles"]

player_x = current_map["spawn"]["x"]
player_y = current_map["spawn"]["y"]

camera_x = 0
camera_y = 0

player_pixel_x = player_x * TILE_SIZE
player_pixel_y = player_y * TILE_SIZE

player_direction = "down"

def get_facing_tile():
    dx, dy = DIRECTIONS[player_direction]

    return player_x + dx, player_y + dy

def interact():
    global game_state, pending_recruit

    x, y = get_facing_tile()

    npc = get_npc_at(current_map, x, y)

    if npc is None and is_side_view(current_map):
        npc = get_npc_at(current_map, player_x, player_y)

    if npc is not None:

        pending_recruit = None

        if "recruit" in npc:
            recruit_id = npc["recruit"]["id"]

            if not party.has_recruited(recruit_id):
                pending_recruit = npc

        dialogue.start(npc)
        game_state = STATE_DIALOGUE

def update_recruitment():
    global game_state, pending_recruit

    if pyxel.btnp(pyxel.KEY_X):
        pending_recruit = None
        game_state = STATE_EXPLORATION
        return

    if pyxel.btnp(pyxel.KEY_Z):
        if pending_recruit is not None:

            recruited = party.recruit(
                pending_recruit["name"],
                pending_recruit["recruit"]["class_id"],
                pending_recruit["recruit"]["id"]
            )

            if recruited:
                remove_recruited_npcs()

        pending_recruit = None
        game_state = STATE_EXPLORATION

def remove_recruited_npcs():
    current_map["npcs"] = [
        npc
        for npc in current_map.get("npcs", [])
        if (
            "recruit" not in npc
            or not party.has_recruited(npc["recruit"]["id"])
        )
    ]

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

    remove_recruited_npcs()

    if is_side_view(current_map):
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

    if can_move(current_map, new_x, new_y):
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

        elif not is_side_view(current_map):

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

def update():
    global game_state, debug_enabled

    if pyxel.btnp(pyxel.KEY_F1):
        debug_enabled = not debug_enabled

    if game_state == STATE_EXPLORATION:
        update_exploration()
    elif game_state == STATE_DIALOGUE:
        if dialogue.update():

            if pending_recruit is not None:
                game_state = STATE_RECRUITMENT
            else:
                game_state = STATE_EXPLORATION

    elif game_state == STATE_RECRUITMENT:
        update_recruitment()

def draw_recruitment():
    if pending_recruit is None:
        return

    x = 16
    y = 64
    width = WIDTH - 32
    height = 112

    pyxel.rect(x, y, width, height, 0)
    pyxel.rectb(x, y, width, height, 7)

    pyxel.text(x + 8, y + 8, "Recruit companion?", 10)
    pyxel.text(
        x + 8,
        y + 28,
        pending_recruit["name"],
        7
    )
    pyxel.text(
        x + 8,
        y + 40,
        pending_recruit["recruit"]["class_id"].upper(),
        7
    )
    pyxel.text(
        x + 8,
        y + 56,
        f"Party members: {len(party.members)}/5",
        7
    )

    if party.is_full():
        pyxel.text(x + 8, y + 76, "Your party is full.", 8)
        pyxel.text(x + 8, y + 94, "Z / X: Back", 7)
    else:
        pyxel.text(x + 8, y + 94, "Z: Recruit", 10)
        pyxel.text(x + 120, y + 94, "X: Cancel", 7)

def draw_player():
    frame = 0

    if is_moving():
        frame = (pyxel.frame_count // 4) % 2

    direction = player_direction

    if is_side_view(current_map):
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

            tile_data = get_tile_data(current_map, x, y)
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
    pyxel.rect(0, 0, WIDTH, 42, 0)

    pyxel.text(4, 4, current_map["name"], 7)

    pyxel.text(
        4, 14,
        f"POS: {player_x}, {player_y} | CAM: {camera_x}, {camera_y}",
        7
    )

    pyxel.text(
        4, 24,
        f"{knight.class_name} LV:{knight.level} HP:{knight.hp}/{knight.max_hp} MP:{knight.mp}/{knight.max_mp}",
        7
    )

    pyxel.text(
        4, 34,
        f"PARTY: {len(party.members)}/{party.MAX_MEMBERS}",
        7
    )

def draw():
    pyxel.cls(0)

    draw_map()
    draw_npcs()
    draw_player()

    if debug_enabled:
        draw_debug()

    if game_state == STATE_DIALOGUE:
        dialogue.draw()

    elif game_state == STATE_RECRUITMENT:
        draw_recruitment()


pyxel.init(WIDTH, HEIGHT, title="Dungeon Crawl Game", fps=FPS)
pyxel.load(str(BASE_DIR / "assets" / "game.pyxres"))
pyxel.run(update, draw)