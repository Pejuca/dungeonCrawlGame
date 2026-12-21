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

        def get_attribute(self, attribute):
            return self.attributes[attribute]

        def restore_hp(self):
            self.hp = self.max_hp

        def restore_mp(self):
            self.mp = self.max_mp