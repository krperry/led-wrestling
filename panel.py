"""Draws what every page shares: the case, digits, menus and captions.

A game's own picture.py adds the playing field.
"""
import pygame

WIDTH, HEIGHT = 1200, 900
BLACK, WHITE, YELLOW = (10, 9, 12), (244, 244, 240), (255, 214, 64)
RED, OFF = (255, 54, 60), (46, 22, 26)
BOARD = pygame.Rect(40, 130, 1120, 570)      # the field, or a menu
ROW, ROWS = 44, 12                           # menu line height, lines shown
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg",
            "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc",
            "8": "abcdefg", "9": "abcdfg", "-": "g"}
BRIGHTNESS = {"dim": 0.55, "regular": 0.8, "bright": 1.0}


class Panel:
    CASE = (38, 44, 58)
    TRIM = (120, 170, 210)

    def __init__(self) -> None:
        self.fonts: dict = {}
        self.brightness = "regular"
        self.contrast = False

    # ---- words -----------------------------------------------------------
    def font(self, size: int, bold: bool = False) -> pygame.font.Font:
        if (size, bold) not in self.fonts:
            self.fonts[size, bold] = pygame.font.SysFont(
                "arial,helvetica,freesans", size, bold=bold)
        return self.fonts[size, bold]

    def text(self, surface, text, center, size=20, color=WHITE,
             bold=True) -> None:
        image = self.font(size, bold).render(text, True, color)
        surface.blit(image, image.get_rect(center=center))

    def wrap(self, text: str, size: int, width: int) -> list[str]:
        lines, line = [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and self.font(size).size(trial)[0] > width:
                lines.append(line)
                trial = word
            line = trial
        return lines + [line]

    # ---- lights ----------------------------------------------------------
    def lit(self, color) -> tuple:
        strength = BRIGHTNESS[self.brightness]
        return tuple(int(c * strength) for c in color)

    def light(self, surface, place, shape="dot", color=RED, size=14) -> None:
        """One light. Each kind of thing has its own shape, not just colour.
        """
        x, y = place
        on = self.lit(WHITE if self.contrast else color)
        if not self.contrast and shape != "off":
            halo = pygame.Surface((size * 4, size * 4))
            for step in range(6, 0, -1):
                part = (7 - step) / 7 * 0.28
                pygame.draw.circle(halo, [int(c * part) for c in on],
                                   (size * 2, size * 2),
                                   size + size * step // 6)
            surface.blit(halo, (x - size * 2, y - size * 2),
                         special_flags=pygame.BLEND_RGB_ADD)
        if shape == "off":
            pygame.draw.circle(
                surface, (90, 90, 90) if self.contrast else OFF, place, 5)
        elif shape == "dot":
            pygame.draw.circle(surface, on, place, size)
        elif shape == "ring":
            pygame.draw.circle(surface, on, place, size, 4)
        elif shape == "square":
            pygame.draw.rect(surface, on, (x - size, y - size, size * 2,
                                           size * 2))
        elif shape == "frame":
            pygame.draw.rect(surface, on, (x - size, y - size, size * 2,
                                           size * 2), 4)
        elif shape in ("diamond", "open diamond"):
            pygame.draw.polygon(surface, on, (
                (x, y - size), (x + size, y), (x, y + size), (x - size, y)),
                0 if shape == "diamond" else 4)
        elif shape == "cross":
            for way in (-1, 1):
                pygame.draw.line(surface, on, (x - size, y - size * way),
                                 (x + size, y + size * way), 6)
        elif shape == "bars":
            for step in (-1, 0, 1):
                pygame.draw.rect(surface, on, (
                    x - size, y + step * size * 3 // 4 - 2, size * 2, 5))
        elif shape in ("up", "down", "left", "right"):
            turn = {"up": (0, -1), "down": (0, 1), "left": (-1, 0),
                    "right": (1, 0)}[shape]
            dx, dy = turn
            pygame.draw.polygon(surface, on, (
                (x + dx * size, y + dy * size),
                (x - dx * size + dy * size, y - dy * size + dx * size),
                (x - dx * size - dy * size, y - dy * size - dx * size)))
        else:
            raise ValueError(f"no such shape: {shape}")

    def digits(self, surface, x, y, text, size=20) -> None:
        """Seven-segment numbers with the top left corner at x, y."""
        thick = max(3, size // 5)
        on = self.lit(YELLOW if self.contrast else RED)
        spots = {"a": (2, 0, size - 2, thick),
                 "g": (2, size, size - 2, thick),
                 "d": (2, 2 * size, size - 2, thick),
                 "f": (0, 2, thick, size - 1),
                 "e": (0, size + 2, thick, size - 1),
                 "b": (size, 2, thick, size - 1),
                 "c": (size, size + 2, thick, size - 1)}
        for char in text:
            if char == ":":
                for dy in (size // 2, size * 3 // 2):
                    pygame.draw.rect(surface, on, (x, y + dy, thick, thick))
                x += thick * 3
                continue
            for name, box in spots.items():
                lit = name in SEGMENTS.get(char, "")
                pygame.draw.rect(surface, on if lit else (30, 14, 18), (
                    x + box[0], y + box[1], box[2], box[3]))
            x += size + thick * 3

    def window(self, surface, center, label, text, size=20) -> None:
        """A black window with a number in it and a label above."""
        thick = max(3, size // 5)
        width = sum(thick * 3 if c == ":" else size + thick * 3
                    for c in text) + 14
        box = pygame.Rect(0, 0, width, size * 2 + thick + 18)
        box.midtop = center[0], center[1] + 14
        pygame.draw.rect(surface, BLACK, box, border_radius=5)
        pygame.draw.rect(surface, WHITE if self.contrast else self.TRIM, box,
                         2, border_radius=5)
        self.digits(surface, box.x + 10, box.y + 9, text, size)
        self.text(surface, label, center, 16)

    def bar(self, surface, rect, level, count, marks=(), label="") -> None:
        """A meter made of lights. marks are the cells to aim for."""
        rect = pygame.Rect(rect)
        gap = rect.h / count
        for i in range(count):
            cell = pygame.Rect(rect.x, round(rect.bottom - (i + 1) * gap) + 3,
                               rect.w, round(gap) - 6)
            if i < level:
                pygame.draw.rect(surface, self.lit(
                    YELLOW if self.contrast or i in marks else RED), cell)
            else:
                pygame.draw.rect(surface, OFF, cell)
            if i in marks:
                pygame.draw.rect(surface, WHITE, cell.inflate(10, 6), 3)
        if label:
            self.text(surface, label, (rect.centerx, rect.y - 16), 18)

    # ---- pages -----------------------------------------------------------
    def case(self, surface) -> None:
        """The box of the game, empty."""
        surface.fill(BLACK)
        pygame.draw.rect(surface, BLACK if self.contrast else self.CASE,
                         (10, 10, WIDTH - 20, HEIGHT - 20), border_radius=30)
        pygame.draw.rect(surface, WHITE if self.contrast else self.TRIM,
                         (10, 10, WIDTH - 20, HEIGHT - 20), 4,
                         border_radius=30)
        pygame.draw.rect(surface, BLACK, BOARD, border_radius=10)
        pygame.draw.rect(surface, WHITE if self.contrast else self.TRIM,
                         BOARD, 2, border_radius=10)

    def caption(self, surface, score, text, prompt, hint) -> None:
        """The score, the last message, what to do now, and the keys."""
        middle = WIDTH // 2
        self.text(surface, score, (middle, 724), 24)
        for i, line in enumerate(self.wrap(text, 23, 1100)[:2]):
            self.text(surface, line, (middle, 758 + i * 28), 23, WHITE,
                      False)
        self.text(surface, prompt, (middle, 822), 28, YELLOW)
        self.text(surface, hint, (middle, 862), 19, (220, 220, 214), False)

    def tip(self, surface, text) -> None:
        """A box that says what to do now."""
        box = BOARD.inflate(-120, -120)
        pygame.draw.rect(surface, BLACK, box, border_radius=8)
        pygame.draw.rect(surface, YELLOW, box, 4, border_radius=8)
        for i, line in enumerate(self.wrap(text, 30, box.w - 60)):
            image = self.font(30).render(line, True, WHITE)
            surface.blit(image, (box.x + 30, box.y + 28 + i * 42))

    def first_row(self, choice: int, count: int) -> int:
        """Long menus scroll. This is the first line that shows."""
        return max(0, min(choice - ROWS // 2, count - ROWS))

    def item_at(self, x, y, count, choice) -> int | None:
        """Which menu line is at this point, or None."""
        row = (y - BOARD.y - 20) // ROW
        if not BOARD.collidepoint(x, y) or not 0 <= row < ROWS:
            return None
        row += self.first_row(choice, count)
        return row if row < count else None

    def menu(self, surface, title, items, choice, whole_item) -> None:
        """A menu, or one page of help when whole_item is set."""
        self.case(surface)
        self.text(surface, title, (WIDTH // 2, 72), 46)
        if whole_item:
            for i, line in enumerate(self.wrap(items[choice], 32, 1020)):
                image = self.font(32).render(line, True, WHITE)
                surface.blit(image, (BOARD.x + 50, BOARD.y + 40 + i * 46))
            return
        first = self.first_row(choice, len(items))
        for i, item in enumerate(items[first:first + ROWS]):
            y = BOARD.y + 20 + i * ROW
            chosen = first + i == choice
            if chosen:
                bar = pygame.Rect(BOARD.x + 20, y, BOARD.w - 40, ROW - 2)
                pygame.draw.rect(surface, (24, 74, 150), bar,
                                 border_radius=6)
                pygame.draw.rect(surface, YELLOW, bar, 3, border_radius=6)
            image = self.font(26, chosen).render(item, True, WHITE)
            surface.blit(image, (BOARD.x + 40, y + 6))
