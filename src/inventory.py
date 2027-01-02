import json
from config import BASE_DIR

def load_items():

    path = BASE_DIR / "data" / "items.json"

    with open(path, "r", encoding = "utf-8") as file:
        return json.load(file)

ITEMS = load_items()

class Inventory:

    def __init__(self, capacity):

        self.capacity = capacity
        self.items = []

    def is_full(self):

        return len(self.items) >= self.capacity

    def add(self, item_id):

        if item_id not in ITEMS:
            return False

        if self.is_full():
            return False

        self.items.append(item_id)

        return True

    def remove(self, item_id):

        if item_id not in self.items:
            return False

        self.items.remove(item_id)

        return True

    def has(self, item_id):

        return item_id in self.ITEMS

    def transfer_to(self, index, destination):

        if destination is self:
            return False

        if not 0 <= index < len(self.items):
            return False

        item_id = self.items[index]

        if not destination.add(item_id):
            return False

        self.items.pop(index)

        return True

    # Talvez adicionar então uma função DISCARD? Em que se verifica se item == IMPORTANT ou not; descarta somete se IMPORTANT
    