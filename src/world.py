import json

from config import BASE_DIR
from sprites import TILESETS


def load_map(map_id):
    map_path = BASE_DIR / "data" / "maps" / f"{map_id}.json"

    with open(map_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_tile_data(map_data, x, y):
    tile = map_data["tiles"][y][x]

    tileset = TILESETS[map_data["tileset"]]

    return tileset[tile]


def get_npc_at(map_data, x, y):
    for npc in map_data.get("npcs", []):

        if npc["x"] == x and npc["y"] == y:
            return npc

    return None


def is_side_view(map_data):
    return map_data.get("perspective", "top_down") == "side_view"


def can_move(map_data, x, y):
    tiles = map_data["tiles"]

    if x < 0 or x >= len(tiles[0]):
        return False

    if y < 0 or y >= len(tiles):
        return False

    if not get_tile_data(map_data, x, y)["walkable"]:
        return False

    npc = get_npc_at(map_data, x, y)

    if npc is not None and npc["solid"]:
        return False

    return True