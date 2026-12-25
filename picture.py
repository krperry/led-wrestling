"""Draws the mat, the beats and the meters."""
import pygame

from game import (COLUMNS, CONTEST, EDGE, FULL, GRIP, HOLD, HOLD_COUNT,
                  MIDDLE, READY, ROWS, SHIFT)
from panel import BLACK, RED, WHITE, YELLOW, Panel

BLUE, GREEN, LINE = (90, 170, 255), (90, 230, 130), (90, 120, 160)
MARKS = {"control": "triangle", "resist": "square", "release": "diamond",
         "strong": "triangle"}


class Mat(Panel):
    CASE, TRIM = (70, 52, 104), (225, 205, 150)
    wide, high = 72, 54

    def spot(self, place: tuple) -> tuple[int, int]:
        return (round(600 + (place[0] - 3) * self.wide),
                round(340 - (place[1] - 3) * self.high))

    def draw(self, surface, game, names=("YOU", "RIVAL")) -> None:
        for who, x in ((0, 170), (1, 1030)):
            self.window(surface, (x, 24), names[who].upper(),
                        f"{game.score[who]:2d}", 28)
        if game.practice:
            self.text(surface, "PRACTICE", (600, 72), 44)
        else:
            left = int(game.clock + 0.99)
            self.window(surface, (540, 24), "TIME",
                        f"{left // 60}:{left % 60:02d}", 28)
            self.window(surface, (700, 24), "PERIOD", str(game.period), 28)
        self.mat(surface, game)
        for who in (0, 1):
            self.side(surface, game, who)
        self.meters(surface, game)

    def mat(self, surface, game) -> None:
        a, b = self.spot((0, ROWS - 1)), self.spot((COLUMNS - 1, 0))
        box = pygame.Rect(a[0] - 36, a[1] - 27, b[0] - a[0] + 72,
                          b[1] - a[1] + 54)
        color = WHITE if self.contrast else LINE
        pygame.draw.rect(surface, color, box, 4, border_radius=8)
        for column in range(COLUMNS):
            for row in range(ROWS):
                self.light(surface, self.spot((column, row)), "off")
        if game.rules.advanced:              # the bonus zone
            a = self.spot((MIDDLE[0], MIDDLE[-1]))
            box = pygame.Rect(a[0] - 34, a[1] - 26, 3 * self.wide - 4,
                              3 * self.high - 2)
            pygame.draw.rect(surface, YELLOW, box, 2)
        places = [self.spot(side.place) for side in game.sides]
        if game.state in (CONTEST, HOLD, SHIFT):
            pygame.draw.line(surface, YELLOW, *places, 12)
        for who in (1, 0):
            side, place = game.sides[who], places[who]
            self.light(surface, place, "square" if who else "dot",
                       BLUE if who else RED, 17)
            if side.reach > 0:
                part = side.reach / game.reach_time()
                pygame.draw.circle(surface, YELLOW, place,
                                   round(23 + 20 * part), 5)
            elif side.brace > 0:
                box = pygame.Rect(0, 0, 52, 46)
                box.center = place
                pygame.draw.rect(surface, WHITE if self.contrast else GREEN,
                                 box, 5)
            elif side.stumble > 0:
                self.text(surface, "...", (place[0], place[1] - 28), 28)
            if game.upper == who:            # a crown for who has control
                x, y = place
                pygame.draw.polygon(surface, YELLOW, [
                    (x - 18, y - 22), (x - 18, y - 38), (x - 8, y - 30),
                    (x, y - 42), (x + 8, y - 30), (x + 18, y - 38),
                    (x + 18, y - 22)])

    def side(self, surface, game, who: int) -> None:
        side = game.sides[who]
        x = 100 if who == 0 else 1100
        self.bar(surface, (x - 20, 190, 40, 270),
                 round(side.energy / FULL * 10), 10, label="ENERGY")
        x = 240 if who == 0 else 960
        word = ("CONTROLS" if game.upper == who else
                "" if game.upper is None else "HELD")
        self.text(surface, word, (x, 215), 28, YELLOW)
        if side.choice:
            self.light(surface, (x, 300), MARKS[side.choice],
                       BLUE if who else RED, 34)
            self.text(surface, side.choice.upper(), (x, 372), 30, YELLOW)
            if side.changed:
                self.text(surface, "CHANGED", (x, 408), 20)
        elif game.choosing:
            self.text(surface, "?", (x, 300), 60)
        elif side.brace > 0:
            self.text(surface, "FIRM", (x, 372), 30, YELLOW)
        elif side.reach > 0:
            self.text(surface, "REACHES", (x, 372), 30, YELLOW)

    def meters(self, surface, game) -> None:
        if game.state not in (CONTEST, HOLD, SHIFT, READY):
            return
        if game.choosing:                    # how much of the beat is left
            box = pygame.Rect(400, 548, 400, 18)
            pygame.draw.rect(surface, (46, 46, 52), box)
            pygame.draw.rect(surface, YELLOW, (
                box.x, box.y, round(box.w * game.left / game.beat_time),
                box.h))
            pygame.draw.rect(surface, WHITE, box, 2)
        if game.upper is None:
            self.text(surface, "BALANCE", (600, 592), 22)
            for at in range(-EDGE, EDGE + 1):
                on = 0 < at <= -game.balance or 0 < -at <= game.balance
                shape = ("diamond" if at == 0 else "off" if not on else
                         "square" if at > 0 else "dot")
                self.light(surface, (600 + at * 60, 630), shape,
                           YELLOW if at == 0 else BLUE if at > 0 else RED,
                           17)
            self.text(surface, "YOU", (370, 630), 22)
            self.text(surface, "RIVAL", (838, 630), 22)
            return
        color, shape = ((RED, "dot") if game.upper == 0 else
                        (BLUE, "square"))
        for x, label, on, many in ((420, "HOLD", game.count, HOLD_COUNT),
                                   (800, "GRIP", game.grip, GRIP)):
            self.text(surface, label, (x, 592), 22)
            for n in range(many):
                self.light(surface, (x + (n - (many - 1) / 2) * 52, 630),
                           shape if n < on else "off", color, 17)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (70, 52, 104), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    pygame.draw.circle(big, LINE, (512, 512), 350, 24)
    pygame.draw.line(big, YELLOW, (380, 512), (644, 512), 60)
    pygame.draw.circle(big, RED, (360, 512), 120)
    pygame.draw.rect(big, BLUE, (560, 400, 224, 224))
