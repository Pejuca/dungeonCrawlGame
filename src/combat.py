import random
import pyxel

from config import WIDTH, HEIGHT


EXT_ENEMY = 0
CNT = 1
EXT_ALLY = 2

class Combatant:

    def __init__(self, actor, side, name = None):
        self.actor = actor
        self.side = side
        self.name = name or actor.name

        if side == "ally":
            self.zone = EXT_ALLY

            dexterity = actor.get_attribute("dex")

        else:
            self.zone = EXT_ENEMY

            dexterity = 10

        self.initiative = (
            dexterity + random.randint(1, 6)
        )

    @property
    def ranged(self):

        if self.side == "ally":
            return self.actor.ranged

        return False

    @property
    def alive(self):

        if self.side == "ally":
            return self.actor.conscious

        return self.actor.hp > 0

    @property
    def damage(self):

        if self.side == "ally":

            attribute = "dex" if self.ranged else "str"
            
            value = self.actor.get_attribute(attribute)

            modifier = (value - 10) // 2

            return max(
                1, self.actor.weapon_damage + modifier
            )

        return self.actor.attack

    @property
    def protection(self):

        if self.side == "ally":

            return self.actor.protection

        return 0

class Combat:

    def __init__(self, party, encounter):

        self.encounter = encounter

        self.combatants = []

        for member in party.members:

            self.combatants.append(
                Combatant(member, "ally")
            )

        for i, enemy in enumerate(encounter.enemies):

            self.combatants.append(
                Combatant(
                    enemy,
                    "enemy",
                    f"{enemy.name} {i + 1}"
                )
            )

        self.turn_order = sorted(
            self.combatants,
            key = lambda unit: unit.initiative,
            reverse = True
        )

        self.turn_index = 0
        self.round = 1

        self.selected = 0
        self.result = None

        self.log = "Combat begins!"

        self.enemy_delay = 12

        self.escape_attackers = []
        self.escape_index = 0

        if not self.check_result():
            while not self.current.alive:
                self.next_turn()

        if encounter.source == "dungeon":
            self.phase = "opening"

        else:
            self.phase = "move"

    @property
    def current(self):
        return self.turn_order[self.turn_index]

    def living_units(self, side):

        return [
            unit
            for unit in self.combatants
            if unit.side == side and unit.alive
        ]

    def opponents(self, unit):

        return [
            target
            for target in self.combatants
            if target.side != unit.side and target.alive
        ]

    def check_result(self):

        if not self.living_units("ally"):
            self.result = "defeat"
            return True

        if not self.living_units("enemy"):
            self.result = "victory"
            return True

        return False

    def next_turn(self):

        if self.check_result():
            return

        while True:

            self.turn_index += 1

            if self.turn_index >= len(self.turn_order):

                self.end_round()

                self.turn_index = 0
                self.round += 1

            if self.current.alive:
                break

        self.phase = "move"
        self.selected = 0
        self.enemy_delay = 12

    def forward_direction(self, unit):

        if unit.side == "ally":
            return -1

        return 1

    def can_move(self, unit, destination):

        if not unit.alive:
            return False

        if destination not in (
            EXT_ENEMY, CNT, EXT_ALLY
        ):
            return False

        if abs(destination - unit.zone) != 1:
            return False

        enemy_ext = (
            EXT_ENEMY
            if unit.side == "ally"
            else EXT_ALLY
        )

        if unit.zone == CNT and destination == enemy_ext:

            for opponent in self.opponents(unit):

                if opponent.zone == CNT:
                    return False

        return True

    def move(self, unit, destination):

        if not self.can_move(unit, destination):
            return False

        unit.zone = destination

        self.log = f"{unit.name} moves."

        return True

    def can_attack(self, attacker, target):

        if not attacker.alive or not target.alive:
            return False

        if attacker.side == target.side:
            return False

        if attacker.ranged:
            return True

        return attacker.zone == target.zone

    def get_targets(self, attacker):

        return [
            target
            for target in self.opponents(attacker)
            if self.can_attack(attacker, target)
        ]

    def hit(self, attacker, target):

        damage = max(1, attacker.damage - target.protection)

        if target.side == "ally":
            target.actor.take_damage(damage)

        else:
            target.actor.hp = max(
                0,
                target.actor.hp - damage
            )

        self.log = (
            f"{attacker.name} hit {target.name}"
            f" for {damage}"
        )

    def attack(self, attacker, target):

        if not self.can_attack(attacker, target):
            return False

        self.hit(attacker, target)

        return True

    def begin_escape(self):

        self.phase = "escape"

        self.escape_attackers = self.living_units(
            "enemy"
        )

        self.escape_index = 0
        self.enemy_delay = 12

        self.log = "The party attempts and escape!"

    def update_escape(self):

        self.enemy_delay -= 1

        if self.enemy_delay > 0:
            return

        self.enemy_delay = 12

        allies = self.living_units("ally")

        if not allies:
            self.result = "defeat"
            return

        if self.escape_index >= len(
            self.escape_attackers
        ):
            self.result = "escaped"
            return

        attacker = self.escape_attackers[
            self.escape_index
        ]

        target = random.choice(allies)

        self.hit(attacker, target)

        self.escape_index += 1

        if not self.living_units("ally"):
            self.result = "defeat"

    def enemy_turn(self):

        unit = self.current

        direction = self.forward_direction(unit)

        retreating = (
            unit.actor.strategy == "cowardly"
            and unit.actor.hp <= unit.actor.max_hp // 3
        )

        if retreating:

            destination = unit.zone - direction

            self.move(unit, destination)

        elif not self.get_targets(unit):

            destination = unit.zone + direction

            self.move(unit, destination)

        targets = self.get_targets(unit)

        if targets:

            target = random.choice(targets)

            self.attack(unit, target)

        else:

            self.log = f"{unit.name} does nothing."

        self.next_turn()

    def options(self):

        if self.phase == "opening":

            return [
                ("Fight", "fight"),
                ("Run", "run")
            ]

        unit = self.current

        if self.phase == "move":

            options = []

            direction = self.forward_direction(unit)

            advance = unit.zone + direction

            retreat = unit.zone - direction

            if self.can_move(unit, advance):
                options.append(
                    ("Advance", "advance")
                )

            if self.can_move(unit, retreat):
                options.append(
                    ("Retreat", "retreat")
                )

            options.append(("Stay", "stay"))
            # options.appens(("Run", "run")) ## Deve aparecer somente no primeiro menu: Fight or Run; se Run, corre, se Fight aí Move ou Attack

            return options

        if self.phase == "action":

            options = []

            if self.get_targets(unit):
                options.append(("Attack", "attack"))

            options.append(("Wait", "wait")) ## Change maybe to defend is Shield in wielded; or always to Block?

            return options

        if self.phase == "target":

            return [
                (
                    f"{target.name} HP: {target.actor.hp}",
                    target
                )
                for target in self.get_targets(unit)
            ]

        return []

    def choose(self, option):

        unit = self.current

        if option == "run":
            self.begin_escape()
            return

        if self.phase == "opening":

            self.phase = "move"

        elif self.phase == "move":

            direction = self.forward_direction(unit)

            if option == "advance":

                self.move(
                    unit,
                    unit.zone + direction
                )

            elif option == "retreat":

                self.move(
                    unit,
                    unit.zone - direction
                )

            self.phase = "action"

        elif self.phase == "action":

            if option == "attack":

                self.phase = "target"

            elif option == "wait":

                self.log = f"{unit.name} waits."

                self.next_turn()

        elif self.phase == "target":

            if self.attack(unit, option):
                self.next_turn()

        self.selected = 0

    def end_round(self):

        for unit in self.combatants:

            if unit.side != "ally":
                continue

            was_dying = unit.actor.dying

            unit.actor.tick_dying()

            if was_dying and unit.actor.dead:
                self.log = f"{unit.name} breathes no more."

    def update(self):

        if self.result is not None:

            if pyxel.btnp(pyxel.KEY_Z):
                return self.result

            return None

        if self.phase == "escape":

            self.update_escape()

            return None

        if self.phase != "opening" and self.current.side == "enemy":

            self.enemy_delay -= 1

            if self.enemy_delay <= 0:

                self.enemy_turn()

            return None

        options = self.options()

        if not options:
            return None

        if pyxel.btnp(pyxel.KEY_UP):

            self.selected = (
                self.selected - 1
            ) % len(options)

        elif pyxel.btnp(pyxel.KEY_DOWN):

            self.selected = (
                self.selected + 1
            ) % len(options)

        if self.phase == "target" and pyxel.btnp(pyxel.KEY_X):

            self.phase = "action"
            self.selected = 0

            return None

        if pyxel.btnp(pyxel.KEY_Z):

            option = options[self.selected][1]

            self.choose(option)

        return None

    def draw(self):

        pyxel.cls(0)

        pyxel.text(
            4, 5,
            f"ROUND {self.round}",
            10
        )

        pyxel.text(
            76, 5,
            f"TURN: {self.current.name}",
            7
        )

        zone_names = [
            "Enemy-side",
            "Center",
            "Ally-side"
        ]

        for zone in range(len(zone_names)):

            x = 4 + zone * 84

            pyxel.rectb(
                x, 17,
                80, 117,
                13
            )

            pyxel.text(
                x + 4,
                22,
                zone_names[zone],
                10
            )

            units = [
                unit
                for unit in self.combatants
                if unit.zone == zone
            ]

            for i, unit in enumerate(units):

                color = (
                    12 if unit.side == "ally"
                    else 8
                )

                status = ""

                if unit.side == "ally":

                    if unit.actor.dead:
                        status = "DEAD"
                        color = 13

                    elif unit.actor.dying:
                        status = f"DY {unit.actor.hp}"
                        color = 8

                    elif unit.actor.stabilized:
                        status = "STABLE"
                        color = 10

                if not unit.alive:
                    color = 13

                label = (
                    f"{unit.name[:12]} "
                    f"{status or unit.actor.hp}"
                )

                pyxel.text(
                    x + 4,
                    36 + i * 9,
                    label,
                    color
                )

        pyxel.text(
            4, 140,
            self.log[:60],
            7
        )

        pyxel.rectb(
            4, 151,
            WIDTH - 8, 85,
            7
        )

        if self.result is not None:

            messages = {
                "victory": "VICTORY!",
                "defeat": "May God grant eternal rest upon your souls...",
                "escaped": "You escaped succesfully!"
            }

            pyxel.text(
                12, 164,
                messages[self.result],
                10
            )

            pyxel.text(
                12, 220,
                "Z: Continue",
                7
            )

            return

        if self.phase == "escape":

            pyxel.text(
                12, 164,
                "Fleeing...",
                10
            )

            return

        if self.phase != "opening" and self.current.side == "enemy":

            pyxel.text(
                12, 164,
                "Enemy turn",
                8
            )

            return

        for i, (label, option) in enumerate(
            self.options()
        ):

            selected = i == self.selected

            prefix = "> " if selected else "  "

            pyxel.text(
                12,
                160 + i * 11,
                prefix + label,
                10 if selected else 7
            )