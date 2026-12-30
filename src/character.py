import json

from config import BASE_DIR


def load_classes():
    path = BASE_DIR / "data" / "classes.json"

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


CLASSES = load_classes()

class Character:

    def __init__(self, name, class_id):
        class_data = CLASSES[class_id]

        self.name = name
        self.class_id = class_id
        self.class_name = class_data["name"]

        self.level = 1
        self.xp = 0

        self.max_hp = class_data["hp"]
        self.hp = self.max_hp

        self.max_mp = class_data["mp"]
        self.mp = self.max_mp

        self.attributes = class_data["attributes"].copy()

        self.stabilized = False

    @property
    def conscious(self):
        return self.hp > 0

    @property
    def dead(self):
        return self.hp <= -4

    @property
    def dying(self):
        return (
            -4 < self.hp <= 0 and not self.stabilized
        )

    def take_damage(self, damage):

        if not self.conscious:
            return

        self.hp = max(0, self.hp - damage)

        if self.hp == 0:
            self.stabilized = False

    def tick_dying(self):

        if self.dying:
            self.hp = max(-4, self.hp - 1)

    def stabilize(self):

        if not self.dying:
            return

        self.hp = 0
        self.stabilized = True

        return True

    def restore_hp(self):

        if self.dead:
            return

        self.hp = self.max_hp
        self.stabilized = False

    def get_attribute(self, attribute):
        return self.attributes[attribute]

    def restore_mp(self):

        if self.dead:
            return

        self.mp = self.max_mp