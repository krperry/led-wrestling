"""Everything around a game: menus, speech, sound, settings and the window.

A game makes a subclass of Shell in main.py. It adds its own pages, options,
keys, sounds and words. The rules are elsewhere, in game.py.
"""
import json
import math
import os
import random
import sys
import tempfile
import time
import webbrowser                        # noqa: F401 (tests replace it)
from pathlib import Path
from typing import Any, Callable

import pygame

import dialog
import gamepad
import gamepad_keys
import sounds
import speech
import together
import waves
from panel import HEIGHT, WIDTH, Panel

# PyInstaller unpacks our files to the folder named by sys._MEIPASS.
ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "assets"
DATA = Path(os.environ.get("APPDATA", Path.home()))

ON_OFF = ("on", "off")
VOLUMES = ("100", "80", "60", "40", "20", "off")
INDICATORS = "Sounds for blind players"
GAME_SOUNDS = "Game sounds"
RESTORE = "Restore the default settings"
REPLAY = "Play the opening announcement"
TRY_SOUND = "Try the sound device again"
ERASE = "Erase the high scores"
SURE = "Are you sure?"
LEARN, QUIZ = "Learn the sounds", "Sound quiz"
# Choices that every game has: the values, then the one it starts on.
COMMON = {
    INDICATORS: (ON_OFF, "on"),
    GAME_SOUNDS: (ON_OFF, "on"),
    "Announcements": (("full", "short", "off"), "full"),
    "Opening announcement": (ON_OFF, "on"),
    "Speakers": (("stereo", "mono"), "stereo"),
    "Master volume": (VOLUMES, "100"),
    "Menu volume": (VOLUMES, "60"),
    "Announcer volume": (VOLUMES, "100"),
    "Light brightness": (("dim", "regular", "bright"), "regular"),
    "High contrast": (ON_OFF, "off"),
    "Full screen": (ON_OFF, "off"),
    **together.options()}                # for game controllers
HOW = {LEARN: " Press Enter to hear each one.",
       QUIZ: " Listen, then choose what you heard. Space plays it again."}
READ_ON = " Press Down Arrow for the next part."

# Keys that screen reader users press for the screen reader, not the game.
CONTROL_KEYS = (pygame.K_LCTRL, pygame.K_RCTRL)
# While the announcer talks these only skip it: nobody has heard the menu.
CHOOSE_KEYS = (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT,
               pygame.K_ESCAPE)
READER_KEYS = CONTROL_KEYS + (
    pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_LALT, pygame.K_RALT,
    pygame.K_LGUI, pygame.K_RGUI, pygame.K_CAPSLOCK, pygame.K_NUMLOCKCLEAR,
    pygame.K_INSERT, pygame.K_KP0)


def plural(count: int, word: str) -> str:
    return f"{count} {word}{'' if count == 1 else 's'}"


def make_speaker() -> tuple[Callable, Callable, Callable]:
    """Speak through JAWS, NVDA or another reader, or Windows speech.

    Returns three functions: speak, whether a screen reader is running (as
    opposed to plain Windows speech), and be quiet.
    """
    return speech.make_speaker()


def load(path: Path) -> dict:
    """A saved file, or nothing if it is missing or damaged."""
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    return saved if isinstance(saved, dict) else {}


def save(path: Path, data: dict) -> None:
    """Write a new file, then swap it in, so a crash cannot damage it."""
    together.save_file(path, data)


class Shell:
    # ---- what each game fills in -----------------------------------------
    NAME = "LED Game"
    VERSION = "0"
    FOLDER: Path | None = None           # where settings go; tests set it
    OPTIONS: dict[str, tuple] = {}
    VOLUME_LINES: tuple = ()             # the game's own volumes, in order
    PAGES: dict[str, list[str]] = {}
    TEXTS: dict[str, list[str]] = {}     # pages of reading
    CHANNELS: dict[str, str] = {}        # sound channel: its volume option
    ALWAYS = ("arcade",)                 # the game sounds; see play()
    RECORDS: dict[str, str] = {}         # high score name: how to say it
    HINT = ""                            # the keys, under the picture
    game: Any = None

    def actions(self) -> dict[str, Callable]:
        """Menu lines that do something."""
        return {}

    def game_key(self, key: int) -> None: ...
    def game_key_up(self, key: int) -> None: ...
    def let_go(self) -> None:
        """Forget every held key."""
    def advance(self, seconds: float) -> None: ...
    def busy(self) -> bool:
        """Is something moving, so that speech and pauses matter?"""
        return False
    def score_line(self) -> str: return ""
    def prompt(self) -> str: return ""
    def what_to_do(self) -> str: return ""
    def go_on_text(self) -> str: return ""
    def learn_items(self) -> list[tuple]:
        """(name, channel, sound, details, side) for each sound."""
        return []
    def board_view(self) -> tuple: return ()
    def draw_board(self, surface: pygame.Surface) -> None: ...
    def try_out(self) -> None:
        """Start a game, for the self-test of a packaged copy."""

    # ---- starting --------------------------------------------------------
    def __init__(self, speak=None, reader=lambda: True, hush=lambda: None,
                 rng: random.Random | None = None, panel=Panel):
        self.folder = self.FOLDER or DATA / self.NAME
        self.options = {**self.OPTIONS, **COMMON, **together.look_option()}
        # Alone, a game has lines for updates and reports. The pack has them
        # for the games inside it.
        self.extras = together.Extras(
            self, self.NAME, self.VERSION,
            gamepad_keys.folder_of(self.NAME)) if together.alone() else None
        self.own: set[str] = set()       # lines that do not follow the pack
        self.pages = {
            **self.PAGES,
            "Settings": [INDICATORS, GAME_SOUNDS, "Announcements", "Speakers",
                         "Volumes",
                         *self.PAGES.get("Settings", []),
                         *together.options(), "Display",
                         "Opening announcement", REPLAY, TRY_SOUND,
                         *together.look_option(), RESTORE],
            "Volumes": ["Master volume", *self.VOLUME_LINES, "Menu volume",
                        "Announcer volume"],
            "Display": ["Light brightness", "High contrast", "Full screen"]}
        if self.extras:
            self.pages["Help"] = [*self.pages["Help"], together.REPORT,
                                  together.FOLDER]
        self.chosen = self.load_options()
        self.records = self.load_records()
        self.rng = rng or random.Random()
        pygame.mixer.pre_init(waves.RATE, -16, 2, 256)
        pygame.display.init()
        pygame.font.init()
        self.speaker, self.reader_running, self.hush = (
            (speak, reader, hush) if speak else make_speaker())
        self.channels: dict[str, pygame.mixer.Channel] = {}
        self.made: dict = {}
        self.open_sound()
        self.open_window()
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        pygame.display.set_caption(self.NAME)
        pygame.key.set_repeat()          # a held key counts as one press
        self.panel = panel()
        self.drawn = None                # what the window shows now

        self.page = "Main menu"          # a menu page, or "game"
        self.choice = 0
        self.back: list[tuple] = []      # the pages behind this one
        self.quiz: tuple | None = None   # (right answer, four choices)
        self.question: tuple | None = None   # what "Are you sure?" is about
        self.count_in = 0.0              # before a stopped game goes on
        self.duck = 0.0                  # sounds are softer while we talk
        self.message = ""
        self.tip = ""                    # the "what to do now" box
        self.deaf = 0.6                  # see key()
        self.pending: list[list] = []    # [seconds left, text]
        self.running = True
        # The announcer waits a moment, so the screen reader can say the
        # window title first. The menu speaks when the announcer is done.
        self.welcome_wait = 1.5
        self.welcoming = self.is_on("Opening announcement") and self.sound_ok
        if not self.welcoming:
            self.greet(1.0)              # after the window title

    def open_sound(self) -> None:
        """Open the sound device, or carry on in silence and say so."""
        self.sound_ok = True
        pygame.mixer.quit()
        try:
            pygame.mixer.init()
        except pygame.error as error:
            print("No sound:", error, file=sys.stderr)
            self.sound_ok = False
            before = os.environ.get("SDL_AUDIODRIVER")
            os.environ["SDL_AUDIODRIVER"] = "dummy"
            pygame.mixer.init()          # silent, so the rest still works
            if before is None:
                del os.environ["SDL_AUDIODRIVER"]
            else:
                os.environ["SDL_AUDIODRIVER"] = before
        self.made.clear()
        names = (*self.CHANNELS, "menu", "announcer")
        pygame.mixer.set_num_channels(len(names))
        pygame.mixer.set_reserved(len(names))
        self.channels = {name: pygame.mixer.Channel(i)
                         for i, name in enumerate(names)}
        try:
            self.welcome = pygame.mixer.Sound(str(ASSETS / "welcome.wav"))
        except (OSError, pygame.error):
            self.welcome = None          # the menu greeting is enough

    def open_window(self) -> None:
        if self.is_on("Full screen"):
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            return
        desktop = together.screen_size()
        height = min(HEIGHT, int(desktop[1] * 0.86))
        self.window = pygame.display.set_mode(
            (height * WIDTH // HEIGHT, height), pygame.RESIZABLE)

    # ---- the opening announcement ----------------------------------------
    def greet(self, wait: float) -> None:
        if self.page == "game":
            return
        trouble = ("" if self.sound_ok else
                   "The sound device did not open, so there are no game "
                   f"sounds. To try again, choose Settings, then {TRY_SOUND}."
                   " ")
        self.say_later(wait, f"{self.NAME}. {trouble}Use Up and Down Arrow, "
                       f"then Enter. {self.page_items()[0]}")

    def stop_welcome(self) -> None:
        self.welcoming = False
        self.channels["announcer"].stop()

    def play_welcome(self) -> None:
        if self.welcome:
            self.welcome.set_volume(self.volume("announcer"))
            self.channels["announcer"].play(self.welcome)
        else:
            self.speak(self.announcement_text())

    @staticmethod
    def announcement_text() -> str:
        try:
            return " ".join((ASSETS / "announcement.txt").read_text(
                encoding="utf-8").split())
        except OSError:
            return "Welcome."

    def update_welcome(self, seconds: float) -> None:
        if self.welcome_wait > 0:
            self.welcome_wait -= seconds
            if self.welcome_wait <= 0:
                if self.welcome is None:
                    self.welcoming = False
                    self.greet(0)
                else:
                    self.play_welcome()
        elif not self.channels["announcer"].get_busy():
            self.welcoming = False
            self.greet(0)

    # ---- choices and high scores -----------------------------------------
    def load_options(self) -> dict[str, str]:
        """The saved choices. Anything senseless gets its default."""
        saved = load(self.folder / "settings.json")
        follow, self.own = together.open_choices(saved)
        found = {name: saved[name] if saved.get(name) in values else default
                 for name, (values, default) in self.options.items()}
        return {**found, **{name: value for name, value in follow.items()
                            if name in found}}

    def save_options(self) -> None:
        save(self.folder / "settings.json", together.to_save(
            self.chosen, self.own, load(self.folder / "settings.json")))

    def load_records(self) -> dict[str, float]:
        saved = load(self.folder / "scores.json")
        return {name: value for name, value in saved.items()
                if name in self.RECORDS and type(value) in (int, float)
                and math.isfinite(value) and value >= 0}

    def is_on(self, name: str) -> bool:
        return self.chosen[name] == "on"

    def extras_on(self, name: str) -> bool:
        """The same, for together.py and gamepad.py."""
        value = self.chosen.get(name) or together.plain_values()[name]
        return value == "on"

    def alone_lines(self) -> list[str]:
        """The end of the main menu of a game that is installed alone."""
        return [together.CHECK] if self.extras else []

    @property
    def indicators(self) -> bool:
        return self.is_on(INDICATORS)

    @property
    def mono(self) -> bool:
        return self.chosen["Speakers"] == "mono"

    @property
    def delay(self) -> float:
        """How late this player's headphones are, in seconds."""
        value = self.chosen.get("Sound delay", "none")
        return 0.0 if value == "none" else int(value) / 1000

    def option_text(self, name: str) -> str:
        value = self.chosen[name]
        if name == "Sound delay" and value != "none":
            value += " milliseconds"
        return f"{name}: {value}"

    def set_option(self, name: str, value: str) -> None:
        self.chosen[name] = value
        self.keep_own(name)
        self.save_options()
        if name == "Full screen":
            self.open_window()
        self.drawn = None

    def keep_own(self, name: str) -> None:
        """The player chose this here, so it stops following the pack."""
        if name in together.plain_values():
            self.own.add(name)

    def keep_record(self, name: str, value: float) -> str:
        """Keep a new high score. Returns words about it, or nothing."""
        if value <= self.records.get(name, 0):
            return ""
        self.records[name] = value
        save(self.folder / "scores.json", self.records)
        return " A new high score!"

    # ---- speech ----------------------------------------------------------
    def say(self, text: str, always=False, reader=False) -> None:
        """Show a message, and speak it if this player wants speech.

        With the sounds for blind players off, a game is silent. Menus and
        help (reader=True) still go to a screen reader if one is running.
        """
        self.pending.clear()
        self.message = text
        self.speak(text, always, reader)

    def speak(self, text: str, always=False, reader=False) -> None:
        reader = reader or self.page != "game"
        if (self.indicators or always
                or (reader and self.reader_running())):
            self.speaker(text, interrupt=True)
            if self.page == "game" and self.busy():
                self.duck = min(4.0, 0.4 + len(text) * 0.06)
                self.set_levels()

    def say_later(self, seconds: float, text: str) -> None:
        self.pending.append([seconds, text])

    def announce(self, wait: float, text: str, needed=False) -> None:
        """Say a result after its sounds. needed: the player must act."""
        if needed or self.chosen["Announcements"] != "off":
            self.pending.clear()
            self.say_later(wait, text)
        else:
            self.message = text          # still on the screen

    @property
    def brief(self) -> bool:
        return self.chosen["Announcements"] == "short"

    def be_quiet(self) -> None:
        """Nothing may talk over the start of play."""
        self.pending.clear()
        if self.indicators:
            self.hush()

    # ---- sound -----------------------------------------------------------
    def volume(self, group: str) -> float:
        name = self.CHANNELS.get(group, f"{group.capitalize()} volume")
        level = 1.0
        for each in ("Master volume", name):
            value = self.chosen[each]
            level *= 0 if value == "off" else int(value) / 100
        return level

    def sound(self, name: str, *details, side: float = 0,
              reach: int = 3) -> pygame.mixer.Sound:
        """A sound from sounds.py or waves.py, kept for the next time.

        side is how far left (below 0) or right it is. reach is the farthest
        it can be.
        """
        key = (name, details, side, reach, self.mono)
        if key not in self.made:
            maker = getattr(sounds, name, None) or getattr(waves, name)
            wave = maker(*details)
            pan = 0.0
            if self.mono:
                if wave.ndim == 2:
                    wave = wave.mean(axis=1)
                wave = waves.with_ticks(wave, side, reach)
            else:
                pan = max(-0.95, min(0.95, side / reach * 0.95))
            self.made[key] = pygame.sndarray.make_sound(
                waves.to_pcm(wave, pan))
        return self.made[key]

    def play(self, group: str, name: str, *details, side: float = 0,
             reach: int = 3, loops: int = 0) -> None:
        """Play now, in place of whatever this group was playing.

        Nothing is ever queued, so a sound cannot come late. Game sounds and
        sounds for blind players each have a switch of their own.
        """
        if not self.is_on(GAME_SOUNDS if group in self.ALWAYS
                          else INDICATORS):
            return
        sound = self.sound(name, *details, side=side, reach=reach)
        self.channels[group].play(sound, loops)
        self.set_level(group)

    def set_level(self, group: str) -> None:
        softer = 0.35 if self.duck > 0 and group in self.CHANNELS else 1.0
        self.channels[group].set_volume(self.volume(group) * softer)

    def set_levels(self) -> None:
        for group in self.CHANNELS:
            self.set_level(group)

    def stop_sounds(self) -> None:
        for channel in self.channels.values():
            channel.stop()

    # ---- help ------------------------------------------------------------
    def menu_help(self) -> str:
        leave = {"Main menu": "Escape closes the game.",
                 "Game menu": "Escape goes on with the game."}.get(
                     self.page, "Left Arrow or Escape goes back.")
        if self.page in self.TEXTS:
            return f"Press Up or Down Arrow to read the other parts. {leave}"
        return ("Press Up or Down Arrow to choose, then Enter or Right "
                f"Arrow. Or click with the mouse. {leave}")

    def show_help(self) -> None:
        """First press: what to do now. Second press: the full help page."""
        if self.tip:
            self.tip = ""
            self.open_help_page()
            return
        text = (self.what_to_do() if self.page == "game"
                else self.menu_help()) + " Press F1 again for the full help."
        if self.page == "game" and (self.busy() or self.count_in > 0):
            self.open_game_menu(silent=True)
        self.pending.clear()
        self.tip = text
        self.speak(text, reader=True)

    def open_help_page(self) -> None:
        if not together.open_page((ASSETS / "help.html").as_uri()):
            self.say("Could not open the web browser. Choose Help in the "
                     "main menu.", reader=True)

    # ---- keys ------------------------------------------------------------
    def key(self, key: int) -> None:
        """Handle one key press.

        A key held down while the game opens, such as the Enter that started
        it, must not count: it would skip the announcer and start a game.
        """
        if self.deaf > 0:
            return
        if key == pygame.K_KP_ENTER:
            key = pygame.K_RETURN
        if key in READER_KEYS:
            # Control quiets the announcer, as it quiets a screen reader.
            if (key in CONTROL_KEYS and self.welcoming
                    and self.welcome_wait <= 0):
                self.stop_welcome()
                self.greet(0.5)
            return
        if self.welcoming:
            self.stop_welcome()
            self.greet(0.5)              # unless this key says something
            if key in CHOOSE_KEYS:       # the menu has not been heard yet
                return
        elif self.page != "game":
            self.channels["announcer"].stop()     # a replay
        if key == pygame.K_F1:
            self.show_help()
            return
        self.tip = ""
        if key in dialog.AGAIN:
            self.say(self.message)
        elif self.page != "game":
            self.menu_key(key)
        elif key == pygame.K_ESCAPE:
            self.open_game_menu()
        elif self.count_in <= 0:
            self.game_key(key)

    def key_up(self, key: int) -> None:
        if self.game and self.page == "game":
            self.game_key_up(key)

    # ---- menus -----------------------------------------------------------
    def open_page(self, page: str, line: str | None = None) -> None:
        """Go to a menu page, starting on the given line or the first."""
        self.back.append((self.page, self.choice))
        self.show_page(page, line)

    def show_page(self, page: str, line: str | None = None) -> None:
        self.page = page
        if page == QUIZ:
            self.new_question()
        items = self.page_items()
        self.choice = items.index(line) if line in items else 0
        how = READ_ON if page in self.TEXTS and len(items) > 1 else HOW.get(
            page, "")
        self.say(f"{self.title()}.{how} {items[self.choice]}")
        if page == QUIZ:
            self.play_question()

    def title(self) -> str:
        if self.page == SURE and self.question:
            return self.question[0]
        return self.page

    def go_back(self) -> None:
        """To the page before this one. From the game menu, to the game."""
        if self.page == "Game menu":
            self.go_on()
            return
        self.channels["menu"].stop()
        self.page, self.choice = self.back.pop()
        self.say(f"{self.title()}. {self.page_items()[self.choice]}")

    def open_game_menu(self, silent=False) -> None:
        """Stop the game where it is."""
        self.stop_sounds()
        self.let_go()
        self.duck = self.count_in = 0.0
        self.pending.clear()
        self.page, self.choice, self.back = "Game menu", 0, []
        self.message = "The game is stopped."
        if not silent:
            self.say(f"Game menu. {self.page_items()[0]}")

    def go_on(self) -> None:
        """Back into the game. If things are moving, count in first."""
        self.page = "game"
        if self.busy():
            self.be_quiet()
            self.message = "Go on."
            self.count_in = 1.2
            self.play("menu", "count_in")
        else:
            self.say(f"Go on. {self.go_on_text()}")

    def leave_game(self) -> None:
        self.stop_sounds()
        self.let_go()
        self.game = None
        self.back = []
        self.duck = self.count_in = 0.0
        self.show_page("Main menu")

    def begin(self, words: str) -> None:
        """Show a game that was just made."""
        self.stop_sounds()
        self.let_go()
        self.page, self.back = "game", []
        self.duck = self.count_in = 0.0
        self.say(words)

    def ask(self, question: str, action: Callable) -> None:
        """Ask before doing something that cannot be undone."""
        self.question = question, action
        self.open_page(SURE)

    def record_lines(self) -> list[str]:
        lines = [words.format(self.records[name])
                 for name, words in self.RECORDS.items()
                 if name in self.records]
        return (lines or ["No high scores yet."]) + [ERASE]

    def page_items(self) -> list[str]:
        if self.page in self.TEXTS:
            return self.TEXTS[self.page]
        if self.page == LEARN:
            return [item[0] for item in self.learn_items()]
        if self.page == QUIZ and self.quiz:
            return [item[0] for item in self.quiz[1]]
        if self.page == SURE:
            return ["No", "Yes"]
        if self.page == "High scores":
            return self.record_lines()
        if self.page in self.options:
            now = self.chosen[self.page]
            return [value[0].upper() + value[1:] + ", selected"
                    * (value == now)
                    for value in self.options[self.page][0]]
        return [self.option_text(line) if line in self.options
                else self.extras.words(line) if self.extras else line
                for line in self.pages[self.page]]

    def menu_key(self, key: int) -> None:
        items = self.page_items()
        if key == pygame.K_ESCAPE:
            if self.page == "Main menu":
                self.running = False
            else:
                self.go_back()
        elif key == pygame.K_LEFT:       # back, but never out of the game
            if self.page not in ("Main menu", "Game menu"):
                self.go_back()
        elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB,
                     pygame.K_HOME, pygame.K_END):
            back = key == pygame.K_UP or (
                key == pygame.K_TAB and pygame.key.get_mods()
                & pygame.KMOD_SHIFT)
            if key == pygame.K_HOME:
                self.choice = 0
            elif key == pygame.K_END:
                self.choice = len(items) - 1
            else:
                self.choice = (self.choice + (-1 if back else 1)) % len(items)
            if self.page not in (LEARN, QUIZ):
                self.play("menu", "move")
            self.say(items[self.choice])
        elif key == pygame.K_SPACE and self.page == QUIZ:
            self.play_question()
        elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
            self.choose()

    def choose(self) -> None:
        if self.page == LEARN:
            self.play_item(self.learn_items()[self.choice])
            return
        if self.page == QUIZ:
            self.answer()
            return
        if self.page in self.TEXTS:
            return
        self.play("menu", "choose")
        if self.page == SURE and self.question:
            words, action = self.question
            yes = self.choice == 1
            self.go_back()
            if yes:
                action()
            return
        if self.page in self.options:
            self.set_option(self.page,
                            self.options[self.page][0][self.choice])
            self.go_back()
            return
        if self.page == "High scores":
            if self.page_items()[self.choice] == ERASE:
                self.ask("Erase all the high scores?", self.erase_records)
            return
        line = self.pages[self.page][self.choice]
        actions = {"Go on with the game": self.go_on,
                   "Leave the game": self.leave_game,
                   "Full help page": self.open_help_page,
                   REPLAY: self.play_welcome,
                   TRY_SOUND: self.retry_sound,
                   RESTORE: lambda: self.ask(
                       "Put all the settings back to their defaults?",
                       self.restore), **self.actions(),
                   **(self.extras.actions() if self.extras else {})}
        if line in actions:
            actions[line]()
        elif line in self.options and self.options[line][0] == ON_OFF:
            self.set_option(line, "off" if self.is_on(line) else "on")
            self.say(self.option_text(line), always=True)
        elif line in self.options:
            self.back.append((self.page, self.choice))
            self.page = line
            self.choice = self.options[line][0].index(self.chosen[line])
            self.say(f"{line}. {self.page_items()[self.choice]}")
        else:
            self.open_page(line)

    def retry_sound(self) -> None:
        self.open_sound()
        self.say("The sound device is open." if self.sound_ok else
                 "The sound device still does not open.", always=True)

    def restore(self) -> None:
        self.chosen = {name: default
                       for name, (_, default) in self.options.items()}
        self.own.clear()
        self.chosen.update({name: value for name, value in
                            together.start_values().items()
                            if name in self.options})
        self.save_options()
        self.open_window()
        self.drawn = None
        self.say("All settings are back to their defaults.", always=True)

    def erase_records(self) -> None:
        self.records = {}
        save(self.folder / "scores.json", {})
        self.choice = 0
        self.say("The high scores are erased.", always=True)

    # ---- the sound lessons -----------------------------------------------
    def play_item(self, item: tuple) -> None:
        """Play a lesson sound even if the indicators are off."""
        _, group, name, details, side = item
        side, reach = side if isinstance(side, tuple) else (side, 3)
        sound = self.sound(name, *details, side=side, reach=reach)
        self.channels["menu"].play(sound)
        self.channels["menu"].set_volume(self.volume(group))

    def new_question(self) -> None:
        choices = self.rng.sample(self.learn_items(), 4)
        self.quiz = (self.rng.choice(choices), choices)
        self.choice = 0

    def play_question(self) -> None:
        if self.quiz:
            self.play_item(self.quiz[0])

    def answer(self) -> None:
        if self.quiz and self.quiz[1][self.choice] == self.quiz[0]:
            self.new_question()
            self.say(f"Right! Next sound. {self.page_items()[0]}")
        else:
            self.say("No, try again.")
        self.play_question()

    # ---- the mouse -------------------------------------------------------
    def click(self, position: tuple[int, int]) -> None:
        """The mouse can choose menu lines. It is never needed."""
        area = self.picture_area()
        if self.tip:
            self.tip = ""
        elif area.collidepoint(position) and self.page != "game":
            row = self.panel.item_at(
                (position[0] - area.x) * WIDTH // area.w,
                (position[1] - area.y) * HEIGHT // area.h,
                len(self.page_items()), self.choice)
            if row is not None and self.page not in self.TEXTS:
                if self.welcoming:       # a click does choose
                    self.stop_welcome()
                self.choice = row
                self.key(pygame.K_RETURN)

    # ---- time ------------------------------------------------------------
    def update(self, seconds: float) -> None:
        self.deaf = max(0.0, self.deaf - seconds)
        if self.welcoming:
            self.update_welcome(seconds)
        for item in list(self.pending):
            item[0] -= seconds
            if item[0] <= 0 and item in self.pending:
                self.say(item[1])
        if self.duck > 0:
            self.duck -= seconds
            if self.duck <= 0:
                self.set_levels()
        if self.page != "game" or self.game is None:
            return
        if self.count_in > 0:
            before = math.ceil(self.count_in / 0.4 - 1e-9)
            self.count_in -= seconds
            after = math.ceil(self.count_in / 0.4 - 1e-9)
            if 0 < after < before:
                self.play("menu", "count_in", after == 1)
            return
        self.advance(seconds)

    # ---- picture ---------------------------------------------------------
    def picture_area(self) -> pygame.Rect:
        """Where the picture sits in the window, whatever its size."""
        w, h = self.window.get_size()
        scale = min(w / WIDTH, h / HEIGHT)
        area = pygame.Rect(0, 0, max(1, int(WIDTH * scale)),
                           max(1, int(HEIGHT * scale)))
        area.center = w // 2, h // 2
        return area

    def view(self) -> tuple:
        """Everything the picture depends on. It is drawn when this changes.
        """
        common = (self.window.get_size(), self.page, self.tip, self.message)
        if self.page != "game":
            return (*common, self.choice, tuple(self.page_items()))
        return (*common, self.board_view(), self.prompt(), self.score_line(),
                self.count_in > 0)

    def draw(self) -> None:
        view = self.view()
        if view == self.drawn:
            return
        self.drawn = view
        panel = self.panel
        panel.brightness = self.chosen["Light brightness"]
        panel.contrast = self.is_on("High contrast")
        reading = self.page in self.TEXTS
        if self.page == "game":
            panel.case(self.screen)
            self.draw_board(self.screen)
            score, hint = self.score_line(), self.HINT
            prompt = "Get ready" if self.count_in > 0 else self.prompt()
        else:
            items = self.page_items()
            title = self.NAME if self.page == "Main menu" else self.title()
            panel.menu(self.screen, title, items, self.choice, reading)
            score = (f"Part {self.choice + 1} of {len(items)}"
                     if reading and len(items) > 1 else "")
            prompt = ""
            hint = ("Up and Down: move   Enter or Right: choose   F1: help   "
                    + ("Esc: quit" if self.page == "Main menu"
                       else "Left or Esc: back"))
        if self.tip:
            panel.tip(self.screen, self.tip)
        panel.caption(self.screen, score, "" if reading else self.message,
                      prompt, hint)
        area = self.picture_area()
        self.window.fill((0, 0, 0))
        self.window.blit(
            pygame.transform.smoothscale(self.screen, area.size), area)
        pygame.display.flip()

    # ---- the main loop ---------------------------------------------------
    def handle(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if not event.mod & pygame.KMOD_ALT:   # Alt+F4, Alt+Tab
                self.key(dialog.key_of(event))
        elif event.type == pygame.KEYUP:
            self.key_up(dialog.key_of(event))
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.click(event.pos)
        elif event.type == pygame.WINDOWFOCUSLOST:
            if self.page == "game" and self.game and (
                    self.busy() or self.count_in > 0):
                self.open_game_menu()
            else:
                self.let_go()

    def run(self) -> None:
        """Run the clock much faster than the picture."""
        before = time.perf_counter()
        next_picture = 0.0
        try:
            while self.running:
                now = time.perf_counter()
                self.update(min(now - before, 0.1))
                before = now
                for event in pygame.event.get():
                    self.handle(event)
                if now >= next_picture:
                    next_picture = now + 1 / 60
                    self.draw()
                pygame.time.wait(1)
        finally:
            self.stop_sounds()
            pygame.quit()


def self_test(app_class: type[Shell], path: str) -> bool:
    """Write a report proving that a packaged copy has all it needs.

    Makes no sound and speaks nothing. Run: the game --self-test FILE
    """
    lines = [f"version {app_class.VERSION}"]

    def check(name, action):
        try:
            lines.append(f"ok {name}: {action()}")
        except Exception as error:
            lines.append(f"FAILED {name}: {error!r}")

    def check_app():
        with tempfile.TemporaryDirectory() as folder:
            return check_game(type("Trial", (app_class,), {
                "FOLDER": Path(folder)}))

    def check_game(trial):               # away from the player's own files
        app = trial(speak=lambda text, interrupt=True: None)
        app.draw()
        app.try_out()
        app.draw()
        items = app.learn_items()
        for _, _, name, details, side in items:
            side, reach = side if isinstance(side, tuple) else (side, 3)
            app.sound(name, *details, side=side, reach=reach)
        return f"{len(items)} sounds"

    check("game", check_app)
    check("help page", (ASSETS / "help.html").stat)
    check("announcement", lambda: pygame.mixer.Sound(
        str(ASSETS / "welcome.wav")).get_length())
    check("sound device", lambda: pygame.mixer.get_init() or 1 / 0)
    check("game controllers", lambda: gamepad.READY or 1 / 0)
    try:
        import accessible_output2
        from accessible_output2 import outputs
        for name in ("nvda", "jaws", "sapi5"):
            check(name, getattr(outputs, name).output_class)
        check("speaking through", lambda: type(
            outputs.auto.Auto().get_first_available_output()).__name__)
        check("NVDA library", lambda: accessible_output2.load_library(
            "nvdaControllerClient64.dll"))
    except Exception as error:
        lines.append(f"FAILED speech: {error!r}")
    with open(path, "w", encoding="utf-8") as report:
        report.write("\n".join(lines) + "\n")
    pygame.quit()
    return any(line.startswith("FAILED") for line in lines)


def main(app_class: type[Shell]) -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        sys.exit(self_test(app_class, sys.argv[2]))
    together.run(app_class, app_class.NAME, app_class.VERSION,
                 gamepad_keys.folder_of(app_class.NAME))
