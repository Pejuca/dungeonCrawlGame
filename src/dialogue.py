import pyxel
import textwrap

from config import (
    WIDTH,
    HEIGHT,
    DIALOGUE_HEIGHT,
    DIALOGUE_MARGIN,
)

class Dialogue:

    def __init__(self):
        self.speaker = ""
        self.text = ""
        self.progress = 0

    def start(self, npc):
        self.speaker = npc["name"]
        self.text = npc["dialogue"]
        self.progress = 0

    def end(self):
        self.speaker = ""
        self.text = ""
        self.progress = 0

    def update(self):
        if pyxel.btnp(pyxel.KEY_Z):

            if self.progress < len(self.text):
                self.progress = len(self.text)

            else:
                self.end()
                return True

            return False

        self.progress = min(
            self.progress + 1,
            len(self.text)
        )

        return False

    def draw(self):
        x = DIALOGUE_MARGIN
        y = HEIGHT - DIALOGUE_HEIGHT - DIALOGUE_MARGIN

        width = WIDTH - DIALOGUE_MARGIN * 2

        pyxel.rect(x, y, width, DIALOGUE_HEIGHT, 0)
        pyxel.rectb(x, y, width, DIALOGUE_HEIGHT, 7)

        pyxel.text(
            x + 8,
            y + 8,
            self.speaker,
            10
        )

        lines = textwrap.wrap(
            self.text,
            width=40
        )

        remaining = self.progress

        for i, line in enumerate(lines):

            visible_line = line[:max(0, remaining)]

            pyxel.text(
                x + 8,
                y + 24 + i * 9,
                visible_line,
                7
            )

            remaining -= len(line) + 1

        if self.progress >= len(self.text):
            pyxel.text(WIDTH - 20, HEIGHT - 16, "Z", 7)