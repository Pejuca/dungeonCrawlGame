import json
from config import BASE_DIR

def load_enemies():
    path = BASE_DIR / "data" / "enemies.json"

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

ENEMIES = load_enemies()

class Enemy:

    def __init__(self, enemy_id):
        data = ENEMIES[enemy_id]

        self.enemy_id = enemy_id
        self.name = data["name"]

        self.max_hp = data["hp"]
        self.hp = self.max_hp

        self.attack = data["attack"]
        self.strategy = data["strategy"]

        self.art = data.get("art")