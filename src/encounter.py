import random
import pyxel
from collections import Counter

from enemy import Enemy

class Encounter:

    def __init__(self, enemy_ids, source, encounter_id=None):
        self.enemies = [
            Enemy(enemy_id)
            for enemy_id in enemy_ids
        ]

        self.source = source
        self.encounter_id = encounter_id

        self.selected = 0

        if source == "overworld":
            self.options = [
                "Fight",
                "Parlay",
                "Run or Hide"
            ]
        else:
            self.options = ["Fight"]

    def update(self):

        if pyxel.btnp(pyxel.KEY_UP):
            self.selected = (
                self.selected - 1
            ) % len(self.options)

        elif pyxel.btnp(pyxel.KEY_DOWN):
            self.selected = (
                self.selected + 1
            ) % len(self.options)

        if pyxel.btnp(pyxel.KEY_Z):
            return self.options[self.selected]

        return None

    def draw(self):

        x = 16
        y = 32
        width = 224
        height = 176

        pyxel.rect(x, y, width, height, 0)
        pyxel.rectb(x, y, width, height, 7)

        pyxel.text(x + 8, y + 8, "ENCOUNTER!", 10)

        art = self.enemies[0].art

        if art is not None:

            bank, u, v = art

            pyxel.blt(
                x + 12,
                y + 30,
                bank,
                u,
                v,
                32,
                32,
                0
            )

        else:
            pyxel.rectb(
                x + 12, y + 30, 32, 32, 13
            )

            pyxel.text(
                x + 26, y + 43, "?", 7
            )

        counts = Counter(
            enemy.name
            for enemy in self.enemies
        )

        for i, (name, count) in enumerate(counts.items()):

            pyxel.text(
                x + 56,
                y + 30 + i * 12,
                f"{count}x {name}",
                7
            )

        for i, option in enumerate(self.options):

            selected = i == self.selected

            prefix = "> " if selected else "  "
            color = 10 if selected else 7

            pyxel.text(
                x + 12,
                y + 92 + i * 18,
                prefix + option,
                color
            )

def check_encounter(map_data, x, y):

    if map_data["type"] == "dungeon":

        for encounter in map_data.get("encounters", []):

            if encounter["x"] == x and encounter["y"] == y:

                return Encounter(
                    encounter["enemies"],
                    "dungeon",
                    encounter["id"]
                )

    elif map_data["type"] == "overworld":

        data = map_data.get("random_encounters")

        if data is None:
            return None

        tile = map_data["tiles"][y][x]

        chance = data["rates"].get(str(tile), 0)

        if random.random() < chance:

            groups = data.get("groups", [])

            if groups:
                enemy_ids = random.choice(groups)

                return Encounter(
                    enemy_ids,
                    "overworld"
                )

    return None