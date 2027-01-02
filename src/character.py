import json
from config import BASE_DIR

from inventory import Inventory, ITEMS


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

        self.inventory = Inventory(6)

        self.equipment = {
            "weapon": None,
            "armor": None,
            "shield": None
        }

        self.equipment.update(
            class_data.get("starting_equipment", {})
        )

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

    @property
    def ranged(self):

        weapon = self.get_equipped_item("weapon")

        if weapon is None:
            return False

        return weapon.get("ranged", False)

    @property
    def weapon_damage(self):

        weapon = self.get_equipped_item("weapon")

        if weapon is None:
            return 1

        return weapon["damage"]

    @property
    def protection(self):

        total = 0

        for slot in ("armor", "shield"):

            item = self.get_equipped_item(slot)

            if item is not None:

                total += item.get("protection", 0)

        return total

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

    def get_equipped_item(self, slot):

        item_id = self.equipment.get(slot)

        if item_id is None:
            return None

        return ITEMS[item_id]

    def equip(self, index):

        if not self.conscious:
            return False

        if not 0 <= index < len(self.inventory.items):
            return False

        item_id = self.inventory.items[index]

        item = ITEMS[item_id]

        slot = item["type"]

        if slot not in self.equipment:
            return False

        if slot == "weapon":

            if item.get("two_handed", False) and self.equipment["shield"] is not None:
                return False

        elif slot == "shield":

            weapon = self.get_equipped_item("weapon")

            if weapon and weapon.get("two_handed", False):
                return False

        old_item = self.equipment[slot]

        self.equipment[slot] = item_id

        if old_item is None:

            self.inventory.items.pop(index)

        else:

            self.inventory.items[index] = old_item

        return True

    def unequip(self, slot):

        if not self.conscious:
            return False

        item_id = self.equipment.get(slot)

        if item_id is None:
            return False

        if not self.inventory.add(item_id):
            return False

        self.equipment[slot] = None

        return True


