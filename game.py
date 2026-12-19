"""Puff - tap to keep a fluffy chick in the air."""

import math
import tkinter as tk
from pathlib import Path

from world import BIRD_X, GROUND, HEIGHT, ROCK_W, WIDTH, World

BEST_FILE = Path.home() / ".puff_best"
FRAME_MS = 16  # about 60 fps


def load_best():
    try:
        return int(BEST_FILE.read_text())
    except (OSError, ValueError):
        return 0


def save_best(score):
    try:
        BEST_FILE.write_text(str(score))
    except OSError:
        pass  # not worth crashing the game over


class Game:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.canvas.pack()

        self.world = World()
        self.best = load_best()
        self.frame = 0
        self.paused = False

        root.bind("<space>", self.press)
        root.bind("<Up>", self.press)
        self.canvas.bind("<Button-1>", self.press)
        root.bind("p", self.toggle_pause)
        root.bind("<Escape>", lambda e: root.destroy())

        self.loop()

    def press(self, _event=None):
        if self.paused:
            self.paused = False
        elif self.world.dead:
            self.world.reset()
        else:
            self.world.flap()

    def toggle_pause(self, _event=None):
        if self.world.started and not self.world.dead:
            self.paused = not self.paused

    def loop(self):
        if not self.paused:
            self.frame += 1
            was_dead = self.world.dead
            self.world.step()
            if self.world.dead and not was_dead and self.world.score > self.best:
                self.best = self.world.score
                save_best(self.best)
        self.draw()
        self.root.after(FRAME_MS, self.loop)

    # ---------- drawing ----------

    def draw(self):
        # redrawing everything each frame is fine for this few shapes
        self.canvas.delete("all")
        self.draw_sky()
        for rock in self.world.rocks:
            self.draw_rock(rock.x, rock.top, -1)
            self.draw_rock(rock.x, rock.bottom, 1)
        self.draw_ground()
        self.draw_bird()
        self.draw_text()

    def draw_sky(self):
        self.canvas.create_rectangle(0, 0, WIDTH, GROUND, fill="#aee2ff", width=0)
        self.canvas.create_oval(310, 40, 365, 95, fill="#ffe45c", width=0)
        for x, y in ((40, 90), (190, 170), (60, 260)):
            for dx, dy, r in ((0, 0, 20), (24, -10, 26), (50, 0, 20)):
                self.canvas.create_oval(
                    x + dx - r, y + dy - r, x + dx + r, y + dy + r, fill="white", width=0
                )
        # far hills
        for x in (-80, 110, 280):
            self.canvas.create_oval(x, 450, x + 240, 680, fill="#b7e08a", width=0)

    def draw_rock(self, x, tip, direction):
        """A tree trunk. direction is -1 for hanging, 1 for standing."""
        end = 0 if direction < 0 else GROUND
        self.canvas.create_rectangle(x + 3, tip, x + ROCK_W - 3, end, fill="#a9713f", width=0)
        for dx in (22, 40):
            self.canvas.create_line(x + dx, end, x + dx, tip, fill="#8a5930", width=3)
        # leaves, kept inside the hitbox so what you see is what you hit
        near, far = sorted((tip, tip + 30 * direction))
        for dx in (0, 20, 40):
            self.canvas.create_oval(x + dx, near, x + dx + 24, far, fill="#3f9e4d", width=0)

    def draw_ground(self):
        self.canvas.create_rectangle(0, GROUND, WIDTH, HEIGHT, fill="#6cbf4b", width=0)
        offset = 0 if self.world.dead else (self.frame * 3) % 40
        for x in range(-offset, WIDTH + 40, 40):
            self.canvas.create_polygon(
                x, GROUND, x + 8, GROUND - 9, x + 16, GROUND, fill="#6cbf4b"
            )

    def draw_bird(self):
        x, y = BIRD_X, self.world.y
        if not self.world.started:
            y += math.sin(self.frame / 10) * 6  # idle bobbing

        # fluff: a ring of small circles around the body
        for i in range(12):
            a = i * math.pi / 6
            fx, fy = x + math.cos(a) * 12, y + math.sin(a) * 12
            self.canvas.create_oval(fx - 6, fy - 6, fx + 6, fy + 6, fill="#ffd966", width=0)
        self.canvas.create_oval(x - 14, y - 14, x + 14, y + 14, fill="#ffd966", width=0)

        wing = -8 if self.world.speed < 0 else 4
        self.canvas.create_oval(x - 14, y - 2 + wing, x + 1, y + 8 + wing, fill="#f4b942", width=0)

        if self.world.dead:
            self.canvas.create_line(x + 3, y - 8, x + 11, y, width=2)
            self.canvas.create_line(x + 3, y, x + 11, y - 8, width=2)
        else:
            self.canvas.create_oval(x + 3, y - 9, x + 11, y - 1, fill="#1b1b1b", width=0)
            self.canvas.create_oval(x + 7, y - 8, x + 10, y - 5, fill="white", width=0)
        self.canvas.create_polygon(x + 12, y + 1, x + 22, y + 4, x + 12, y + 8, fill="#f07c3e")

    def label(self, y, text, size=16):
        font = ("Helvetica", size, "bold")
        self.canvas.create_text(WIDTH / 2 + 2, y + 2, text=text, font=font, fill="#24506b")
        self.canvas.create_text(WIDTH / 2, y, text=text, font=font, fill="white")

    def draw_text(self):
        if self.world.started:
            self.label(50, str(self.world.score), 36)
        else:
            self.label(170, "Puff", 44)
            self.label(380, "Press Space or click to fly")
            self.label(410, f"Best: {self.best}", 13)

        if self.world.dead:
            self.label(240, "Ouch!", 32)
            self.label(290, f"Score {self.world.score}   Best {self.best}")
            self.label(325, "Press Space to try again", 13)
        elif self.paused:
            self.label(260, "Paused", 28)


def main():
    root = tk.Tk()
    root.title("Puff")
    root.resizable(False, False)
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
