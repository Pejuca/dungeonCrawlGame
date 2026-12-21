
TILESETS = {
    "overworld": {
        0: {"sprite": (0, 48, 0),  "walkable": True}, # Grass
        1: {"sprite": (0, 32, 0),  "walkable": False}, # Water
        2: {"sprite": (0, 64, 0),  "walkable": False}, # Mountain
        3: {"sprite": (0, 96, 0),  "walkable": True}, # Forest
        4: {"sprite": (0, 16, 0),  "walkable": True}, # Road
        5: {"sprite": (0, 112, 0), "walkable": True}, # Settlement
        6: {"sprite": (0, 80, 0),  "walkable": True}, # Bridge
        7: {"sprite": (0, 128, 0), "walkable": True}, # Cave entrance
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

    "dungeon": {
        0: {"sprite": (1, 16, 96),  "walkable": True},  # Floor
        1: {"sprite": (1, 0, 96), "walkable": False}, # Wall
        2: {"sprite": (1, 0, 112), "walkable": True},  # Stairs
        3: {"sprite": (1, 16, 112), "walkable": False}, # Rubble
        4: {"sprite": (1, 32, 96), "walkable": False}, # Altar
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