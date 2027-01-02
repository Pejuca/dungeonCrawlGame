from character import Character
from inventory import Inventory


class Party:

    MAX_MEMBERS = 5

    def __init__(self, leader):
        self.leader = leader
        self.members = [leader]
        self.recruited_ids = set()

        self.traveler_case = Inventory(12)

    def is_full(self):
        return len(self.members) >= self.MAX_MEMBERS

    def has_recruited(self, recruit_id):
        return recruit_id in self.recruited_ids

    def recruit(self, name, class_id, recruit_id):

        if self.is_full():
            return False

        if self.has_recruited(recruit_id):
            return False

        if class_id == "knight":
            return False

        character = Character(name, class_id)

        self.members.append(character)
        self.recruited_ids.add(recruit_id)

        return True

    def restore_all(self):
        for member in self.members:
            member.restore_hp()
            member.restore_mp()