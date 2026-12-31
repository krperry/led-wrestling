"""LED Wrestling, for blind and sighted players. Run: uv run main.py"""
import pygame

import shell
from game import (ANSWER, COLUMNS, CONTEST, CONTROL, COST, DOWN, FULL, GRIP,
                  HOLD, HOLD_COUNT, LEFT, LEVELS, LOW, MIDDLE, NEUTRAL,
                  OVER, READY, RELEASE, RESIST, RIGHT, ROWS, SET, SHIFT,
                  SHOW, STRONG, STYLES, UP, Game, Rules, kind)
from gamemenu import DRILLS, EXTENDED, GameMenu, choices
from picture import Mat
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

ARROWS = {pygame.K_UP: UP, pygame.K_DOWN: DOWN,
          pygame.K_LEFT: LEFT, pygame.K_RIGHT: RIGHT}
CHOICE_KEYS = {pygame.K_SPACE: CONTROL, pygame.K_x: RESIST,
               pygame.K_c: RELEASE, pygame.K_z: STRONG}
KEY_NAMES = {CONTROL: "Space", RESIST: "X", RELEASE: "C", STRONG: "Z"}
AGAIN, CAREER = "Start this game again", "Career"
TWO, LESSON = "Two players, one after the other", "Lesson, step by step"
CAREER_LEVELS = ("easy", "standard", "standard", "challenging")

HELP = [
    "Score more points than your opponent in two periods of 90 seconds. "
    "First you walk up to each other. Then you contest in slow beats.",
    "Press the Space bar to start. Two low notes say get ready, and a bell "
    "says go.",
    "The arrow keys walk on the mat, which has 7 columns and 7 rows. Up "
    "Arrow goes up in the picture.",
    "You hear your opponent shuffle. The side tells left or right. If the "
    "note bends up, they are higher up than you, and if it bends down, lower "
    "down. It comes faster as you get closer.",
    "When it has a double bell in it, you are side by side, or one above the "
    "other. Now press the Space bar to reach for them. The contest begins "
    "when your reach ends, unless they step away.",
    "They reach for you too, with a rising, wobbling sound. Step away before "
    "it ends, or press X to stand firm. Whoever stood firm starts with the "
    "better balance.",
    "In a contest, a wooden block starts each beat. In every beat, both make "
    "a choice. Space is control, X is resist, and C is release.",
    "Control beats release. Resist beats control. Release beats resist.",
    "Your opponent's choice can be heard. Control pushes up: answer with X. "
    "Resist is three hard knocks: answer with C. Release is a whistle that "
    "falls: answer with Space.",
    "Each of you may change once in every beat. If you answer at once, they "
    "may have time to answer you. If you wait too long, the beat is over. A "
    "tick tells you that a quarter of the beat is left.",
    "Whoever wins a beat gets balance. You hear it as bells for you, or low "
    "buzzes for them: one, two or three. At three, you take them down. That "
    "is 2 points, and you have control.",
    "Two high blocks at the start of a beat mean that you have control. A "
    "low growl means that they have. The three keys stay the same.",
    "If you have control, win 4 beats, and the hold is complete: 3 points. "
    "If they have control, win 3 beats to get out. Get out with C for 1 "
    "point, or with Space or X to turn it round, for 2 points.",
    "Every beat that the lower side wins starts the hold again from "
    "nothing.",
    "If one side releases while the other releases too, or does nothing, "
    "both come apart. Then both go back to their places. The same happens "
    "when a contest leaves the mat.",
    "Choices cost energy: control 12, release 8, and resist 6. A beat "
    "without a choice gives you a rest. When you hear your heart, rest.",
    "With the advanced moves, Z is strong control. It counts double, but "
    "costs 20, and you must do without it in the next beat. If it loses "
    "while you hold them, your grip loses two. A takedown in the middle nine "
    "squares scores 1 point more.",
    "To ask: S for the score, D for where your opponent is, E for energy, "
    "balance and hold, G for what you can do now, T for the time, and K for "
    "numbers.",
    "Backspace or Grave, the key above Tab, says the last message again. "
    "Escape stops the match. F1 tells you what to do now.",
]
GUIDE = [
    "Start with Learn the sounds. The three choices of the opponent matter "
    "most: a push up, three knocks, and a falling whistle.",
    "The lesson goes through a whole match step by step. It stops before "
    "each new part, and tells you what to do. Beats last 4 seconds.",
    "Moving around: your opponent stands still. Walk until you hear the "
    "double bell.",
    "Reaching: you stand side by side. Press Space.",
    "The contest: beat after beat. After each one you hear what both chose, "
    "and what would have won.",
    "On top, and Held: the same, but one of you has control.",
    "Sparring: a whole match with an easy opponent and no clock.",
    "Beats in practice are as long as the Difficulty in Options says. "
    "Choose easy first.",
]
LESSON_TEXT = {
    CONTEST: "Now the contest. After each wooden block, listen to your "
             "opponent. A push up is control: press X. Three knocks are "
             "resist: press C. A falling whistle is release: press Space. "
             "Win until you hear three bells. Press Space to go on.",
    "top": "Now you have control. The keys are the same. Win 4 beats to "
           "complete the hold. Press Space to go on.",
    "bottom": "Now they have control. The keys are the same. Win 3 beats to "
              "get out. If the third one is C, you escape. If it is Space or "
              "X, you turn it round. Press Space to go on."}


class App(GameMenu, Shell):
    NAME, VERSION = "LED Wrestling", "1.5.0"
    CHANNELS = {
        "player": "Player volume", "rival": "Opponent volume",
        "choice": "Choice volume", "beat": "Beat volume",
        "result": "Result volume", "heart": "Energy volume",
        "clock": "Clock volume", "arcade": "Bell volume"}
    GAMES = {EXTENDED: ("Wrestle the computer", "Easy match",
                        "Challenging match", CAREER, TWO, "Custom match")}
    GAME_OPTIONS = {EXTENDED: ["Difficulty", "Opponent", "Moves", "Periods",
                               "Seconds in a period", "A complete hold",
                               "Tied matches", DRILLS]}
    OPTIONS = {
        **choices(GAMES),
        "Difficulty": (tuple(LEVELS), "easy"),
        "Opponent": (tuple(style.title for style in STYLES),
                     STYLES[0].title),
        "Moves": (("simple", "advanced"), "simple"),
        "Periods": (("1", "2", "3"), "2"),
        "Seconds in a period": (("60", "90", "120"), "90"),
        "A complete hold": (("3 points", "wins the match"), "3 points"),
        "Tied matches": (("next points win", "stay a tie"),
                         "next points win"),
        "Player volume": (VOLUMES, "60"),
        "Opponent volume": (VOLUMES, "80"),
        "Choice volume": (VOLUMES, "100"),
        "Beat volume": (VOLUMES, "80"),
        "Result volume": (VOLUMES, "100"),
        "Energy volume": (VOLUMES, "80"),
        "Clock volume": (VOLUMES, "40"),
        "Bell volume": (VOLUMES, "80"),
        "Pulse of the opponent": (ON_OFF, "on")}
    ALWAYS = ("arcade", "result")
    PAGES = {
        DRILLS: [LESSON, "Moving around", "Reaching", "The contest",
                 "On top", "Held", "Sparring", "Practice guide"],
        "Settings": ["Pulse of the opponent"],
        "Help": [LEARN, QUIZ, "How to play", "Full help page", "About"],
        "Game menu": ["Go on with the game", AGAIN, "Settings", "Help",
                      "Leave the game"]}
    VOLUME_LINES = tuple(CHANNELS.values())
    TEXTS = {
        "How to play": HELP, "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. A new arcade game in the "
                  "style of old LED handhelds, with rules of its own. It "
                  "does not show or teach real wrestling. It is not "
                  "connected with any maker or league. The source code is "
                  "at github.com/krperry/led-wrestling."]}
    RECORDS = {
        "career": "Most wins in a career: {}",
        "standard": "Best win against the computer: by {} points",
        "challenge": "Best win in a challenging match: by {} points"}
    HINT = ("Arrows: walk   Space: reach, control   X: resist   C: release   "
            "G: what now   F1: help")

    def __init__(self, **more):
        self.held: list[int] = []
        self.pulse = self.beat = 0.0     # until the rival, or your heart
        self.hurried = False             # has this beat's tick been heard?
        self.career: int | None = None
        self.turns: list | None = None
        self.record = ""
        self.last_far = 0                # the distance after the last step
        self.message_left = ""           # said together with the next one
        self.restart = (None, "", "", None, None)
        super().__init__(panel=Mat, **more)

    # ---- starting --------------------------------------------------------
    def start(self, rules, words="", record="", career=None, turns=None,
              seed=None):
        self.restart = (rules, words, record, career, turns)
        self.record, self.career = record, career
        if seed is None:
            seed = self.rng.randrange(10 ** 9)
        self.turns = turns if turns is None else list(turns)
        self.game = Game(rules, seed)
        self.pulse = self.beat = 0.0
        self.last_far, self.message_left = self.far, ""
        self.begin(words + self.start_text())

    def start_again(self):
        rules, words, record, career, turns = self.restart
        if career is not None:           # a career starts from the bottom
            self.start_career(0)
        else:
            self.start(rules, words, record, None, turns and [])

    def start_career(self, beaten):
        level = CAREER_LEVELS[min(beaten, len(CAREER_LEVELS) - 1)]
        self.start(Rules(level, beaten % len(STYLES),
                         advanced=beaten >= len(STYLES) - 1),
                   f"Career, match {beaten + 1}. ", career=beaten)

    def custom_rules(self):
        c = self.chosen
        return Rules(
            c["Difficulty"], [s.title for s in STYLES].index(c["Opponent"]),
            c["Moves"] == "advanced", int(c["Periods"]),
            float(c["Seconds in a period"]),
            pin=c["A complete hold"] == "wins the match",
            extra=c["Tied matches"] == "next points win")

    def try_out(self):
        self.start(Rules(), seed=1)
        self.game.begin()

    def actions(self):
        c = self.chosen

        def drill(name, words):
            return lambda: self.start(Rules(
                c["Difficulty"], 3, c["Moves"] == "advanced", drill=name),
                words)
        return {
            "Play": self.play_chosen,
            "Wrestle the computer": lambda: self.start(
                Rules(), "", "standard"),
            "Easy match": lambda: self.start(Rules("easy"), "Easy match. "),
            "Challenging match": lambda: self.start(
                Rules("challenging", 3, True),
                "Challenging match, with the advanced moves. ", "challenge"),
            CAREER: lambda: self.start_career(0),
            TWO: lambda: self.start(
                self.custom_rules(), "Two players. Both meet the same "
                "opponent, one after the other. Player 1 begins. ",
                turns=[]),
            "Custom match": lambda: self.start(
                self.custom_rules(), "Custom match. "),
            LESSON: lambda: self.start(
                Rules("easy", 3, drill="lesson"), "The lesson. Walk with the "
                "arrow keys until you hear a double bell. Then press Space "
                "to reach. "),
            "Moving around": drill(
                "move", "Moving around. Your opponent stands still. "),
            "Reaching": drill(
                "reach", "Reaching. You stand side by side. Press Space "
                "after the bell. "),
            "The contest": drill("contest", "The contest. "),
            "On top": drill("top", "On top. You have control. "),
            "Held": drill("bottom", "Held. Your opponent has control. "),
            "Sparring": lambda: self.start(
                Rules("easy", 3, c["Moves"] == "advanced", drill="spar"),
                "Sparring. An easy opponent, and no clock. "),
            AGAIN: self.start_again}

    # ---- keys ------------------------------------------------------------
    def game_key(self, key):
        g = self.game
        ask = {pygame.K_s: self.score_text, pygame.K_d: self.place_text,
               pygame.K_l: self.place_text,
               pygame.K_e: self.energy_text, pygame.K_g: self.legal_text,
               pygame.K_p: self.legal_text,
               pygame.K_t: self.clock_text, pygame.K_k: self.numbers_text}
        if key in ask:
            self.say(ask[key]())
        elif g.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.after_match()
                return
        elif g.state == READY:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.be_quiet()
                g.begin()
            elif key in ARROWS or key in CHOICE_KEYS:
                self.play("player", "not_now")
        elif key in ARROWS:
            if key not in self.held:
                self.held.append(key)
            g.hold(ARROWS[key])
        elif key not in CHOICE_KEYS or g.state in (SET, SHOW):
            pass
        elif key == pygame.K_z and not g.rules.advanced:
            self.play("player", "not_now")
        elif g.state == NEUTRAL:
            if key == pygame.K_SPACE:
                g.reach(0)
            elif key == pygame.K_x:
                g.brace(0)
            else:                        # nothing to release or to press
                self.play("player", "not_now")
        elif g.choosing:
            g.choose(0, CHOICE_KEYS[key])
        else:                            # between two beats
            self.play("player", "locked")
        self.show_events()

    def game_key_up(self, key):
        if key in self.held:
            self.held.remove(key)
            g = self.game
            g.held = ARROWS[self.held[-1]] if self.held else None

    def let_go(self):
        self.held = []
        if self.game:
            self.game.held = self.game.tapped = None

    # ---- time ------------------------------------------------------------
    def busy(self):
        return self.game is not None and self.game.state not in (READY, OVER)

    def advance(self, seconds):
        self.game.update(seconds)
        self.show_events()
        g = self.game
        if g is None:
            return
        if g.state in (NEUTRAL, CONTEST, HOLD):
            self.beat -= seconds
            if g.sides[0].energy < LOW and self.beat <= 0:
                self.beat = 0.55 + g.sides[0].energy / 60
                self.play("heart", "heart")
        if g.state == NEUTRAL:
            self.pulse -= seconds
            if g.sides[1].reach > 0:     # nothing hides a reach
                self.pulse = max(self.pulse, 0.15)
            elif self.pulse <= 0:
                self.pulse = 0.24 + 0.13 * g.distance
                if self.chosen["Pulse of the opponent"] == "on":
                    self.from_rival("rival", "presence", self.above, g.near)
        elif g.choosing and not self.hurried \
                and g.left <= g.beat_time / 4:
            self.hurried = True
            self.play("beat", "hurry")

    @property
    def side(self):
        a, b = (side.place for side in self.game.sides)
        return b[0] - a[0]

    @property
    def above(self):
        a, b = (side.place for side in self.game.sides)
        return b[1] - a[1]

    @property
    def far(self):
        return abs(self.side) + abs(self.above)

    def closer(self):
        before, self.last_far = self.last_far, self.far
        return (before > self.last_far) - (before < self.last_far)

    def from_rival(self, group, name, *details):
        self.play(group, name, *details, side=self.side, reach=COLUMNS - 1)

    # ---- what happened ---------------------------------------------------
    def show_events(self):
        for name, *details in self.game.take_events() if self.game else ():
            handler = getattr(self, "on_" + name.replace(" ", "_"), None)
            if handler:
                handler(*details)

    def name(self, who):
        return "you" if who == 0 else self.game.style.title

    def on_set(self):
        self.last_far = self.far
        self.play("arcade", "get_set")

    def on_go(self):
        self.play("arcade", "go")
        self.pulse, self.beat = 0.25, 0.4
        if self.held:                    # an arrow that is down already
            self.game.held = ARROWS[self.held[-1]]

    def on_step(self, who, place):
        closer = self.closer()
        if who:
            self.from_rival("rival", "rival_step", self.above, closer)
            self.pulse = max(self.pulse, 0.2)
        else:
            bonus = self.game.rules.advanced and all(
                at in MIDDLE for at in place)
            self.play("player", "step", place[1], bonus, side=place[0] - 3)
            self.pulse = min(self.pulse, 0.12)

    def mine(self, who, sound):
        if not who:
            self.play("player", sound)

    def on_edge(self, who):
        self.mine(who, "edge")

    def on_bump(self, who):
        self.mine(who, "bump")

    def on_busy(self, who):
        self.mine(who, "locked")

    def on_tired(self, who):
        self.mine(who, "tired")

    def on_too_far(self, who):
        self.mine(who, "my_miss")

    def on_not_now(self):
        self.play("player", "not_now")

    def on_reach(self, who, seconds):
        if who:
            self.channels["rival"].stop()
            self.from_rival("choice", "rival_reach", seconds)
        else:
            self.play("player", "my_reach")

    def on_reach_missed(self, who):
        self.channels["choice"].stop()
        self.play("result", "rival_miss" if who else "my_miss")

    def on_brace(self, who):
        if who:
            self.from_rival("rival", "rival_brace")
        else:
            self.play("player", "my_brace")

    def on_contest(self, better):
        self.channels["choice"].stop()
        self.channels["rival"].stop()
        self.play("result", "contest", better)

    def on_beat(self, upper, seconds):
        self.hurried = False
        self.play("beat", "beat", upper)

    def on_choice(self, who, choice):
        if who:
            self.play("choice", "rival_choice", choice)
        else:
            self.play("player", "my_choice", choice)

    def on_even(self):
        self.play("result", "even")

    def on_swing(self, balance, won):
        self.play("result", "swing", balance, won)

    def on_pushed(self, won):
        self.play("rival", "pushed", won)

    def on_hold(self, who, count):
        self.play("result", "hold", who, count)

    def on_grip(self, upper, left):
        self.play("result", "grip", upper, left)

    def on_points(self, who, points, why):
        if why == "escape":
            self.play("rival", "escape", who)
        self.play("arcade", "points", who, points)
        words = {"takedown": "Takedown", "reversal": "Turned round",
                 "escape": "Escape", "held": "The hold is complete"}[why]
        a, b = self.game.score
        self.message_left = (f"{words}: {plural(points, 'point')} for "
                             f"{self.name(who)}. {a} to {b}. ")

    message_left = ""

    def on_shift(self, upper):
        self.play("result", "shift", upper)
        words = "You have control." if upper == 0 else "They have control."
        self.announce(0.5, self.message_left + words)
        self.message_left = ""

    def on_part(self, why):
        words = {"apart": "You came apart.",
                 "off the mat": "Off the mat. Back to the middle.",
                 "too long": "Nobody gets ahead. Back to your places."
                 }.get(why, "")
        if why not in ("escape", "done"):
            self.play("rival", "part")
        self.announce(0.5, (self.message_left + words).strip())
        self.message_left = ""

    def on_lesson(self, part):
        text, self.message_left = self.message_left, ""
        self.announce(0.3, text + LESSON_TEXT[part], needed=True)

    def on_judged(self, mine, theirs, won):
        if self.game.rules.drill == "lesson" or won != 0:
            self.announce(0.5, self.judged_text(mine, theirs, won),
                          needed=True)

    def judged_text(self, mine, theirs, won):
        """What both chose in the last beat, and what would have won."""
        text = f"They chose {theirs or 'nothing'}."
        if won == 0:
            return f"Good. {text}"
        if theirs is None:
            return f"{text} Space wins then."
        best = ANSWER[kind(theirs)]
        return f"{text} {KEY_NAMES[best]}, {best}, beats it."

    def on_time(self, left):
        self.play("clock", "tick")

    def on_period(self, number, a, b):
        self.play("arcade", "ring_bell")
        g = self.game
        self.message_left += f"Period {number} is over, {a} to {b}. "
        if g.period < g.rules.periods or number < g.rules.periods:
            self.announce(1.1, f"{self.message_left}Press Space for period "
                          f"{number + 1}.", needed=True)
            self.message_left = ""

    def on_extra(self):
        self.announce(1.1, "A tie! The next points win. Press Space.",
                      needed=True)
        self.message_left = ""

    def on_over(self, winner, how):
        g = self.game
        mine = winner == 0
        self.channels["choice"].stop()
        self.play("arcade", "victory" if mine else "defeat" if winner == 1
                  else "ring_bell")
        text = ("The match is a tie." if winner is None else
                "You win the match!" if mine else
                f"{g.style.title} wins the match.")
        a, b = g.score
        if self.message_left.endswith(f"{a} to {b}. "):
            points = ""                  # it has just been told
        else:
            points = f" {a} to {b}."
        self.announce(1.4, f"{self.message_left}{text}{points}"
                      f"{self.after_words(mine)}", needed=True)
        self.message_left = ""

    def after_words(self, mine):
        """Records, the next opponent, or the other player's turn."""
        margin = self.game.score[0] - self.game.score[1]
        if self.career is not None:
            if not mine:
                return (f" Your career ends with "
                        f"{plural(self.career, 'win')}. Press Enter for the "
                        "menu.")
            self.career += 1
            extra = self.keep_record("career", self.career)
            return f"{extra} Press Enter for the next opponent."
        if self.turns is not None:
            self.turns.append((bool(mine), margin))
            if len(self.turns) == 1:
                return " Player 2, press Enter to meet the same opponent."
            one, two = self.turns
            who = ("Both did equally well." if one == two else
                   f"Player {1 if one > two else 2} did better.")
            return f" {who} Press Enter for the menu."
        extra = (self.keep_record(self.record, margin) if self.record
                 and mine else "")
        return f"{extra} Press Enter for the menu."

    def after_match(self):
        if self.career is not None and self.game.winner == 0:
            self.start_career(self.career)
        elif self.turns is not None and len(self.turns) == 1:
            rules, seed, turns = self.restart[0], self.game.seed, self.turns
            self.start(rules, "Player 2. ", turns=turns, seed=seed)
        else:
            self.leave_game()

    # ---- words -----------------------------------------------------------
    def start_text(self):
        g = self.game
        meet = "" if g.practice else (
            f"Your opponent is {g.style.title}, who {g.style.about}. ")
        return meet + "Press Space to start."

    def place_text(self):
        g = self.game
        x, y = g.sides[0].place
        side, above, where = self.side, self.above, []
        if side:
            where.append(plural(abs(side), "column") + (
                " right" if side > 0 else " left"))
        if above:
            where.append(plural(abs(above), "row") + (
                " up" if above > 0 else " down"))
        near = "In reach." if g.near else "Out of reach."
        return (f"{g.style.title}: {' and '.join(where)}. {near} You are in "
                f"column {x + 1} of {COLUMNS}, row {y + 1} of {ROWS}.")

    def energy_text(self):
        g = self.game
        you, rival = (round(side.energy) for side in g.sides)
        text = f"Your energy: {you} of {FULL:.0f}. {g.style.title}: {rival}."
        if g.upper is not None and g.state in (HOLD, SHIFT):
            who = "You have" if g.upper == 0 else f"{g.style.title} has"
            return (f"{text} {who} control. Hold: {g.count} of "
                    f"{HOLD_COUNT}. Grip: {g.grip} of {GRIP}.")
        if g.state in (CONTEST, SHIFT):
            who = ("even" if g.balance == 0 else
                   f"{abs(g.balance)} for {self.name(g.balance < 0)}")
            return f"{text} Balance: {who}."
        return text

    def legal_text(self):
        """Where the match stands, and which keys do something now."""
        g = self.game
        where = {READY: "Waiting for you.", SET: "Get ready.",
                 SHOW: "Both go back to their places.",
                 SHIFT: "Get ready for the first beat.",
                 OVER: "The match is over.", NEUTRAL: "On your feet.",
                 CONTEST: "The contest."}.get(g.state) or (
            "You have control." if g.upper == 0 else "They have control.")
        if g.state == NEUTRAL:
            keys = ("Space reaches, " if g.near else "") + \
                "X stands firm, and the arrows walk."
            return f"{where} {keys}"
        if g.state not in (CONTEST, HOLD):
            return f"{where} {self.go_on_text()}" if g.state in (
                READY, OVER) else where
        rival, me = g.sides[1].choice, g.sides[0].choice
        chose = f" They chose {rival}." if rival else ""
        if me:
            chose += f" You chose {me}."
        legal = [f"{KEY_NAMES[c]} is {c}" for c in g.legal() if c]
        if legal:
            return f"{where}{chose} {', '.join(legal)}."
        return f"{where}{chose} Wait for the next beat."

    def score_text(self):
        g = self.game
        t = g.trial
        if g.practice and t.count:
            return f"You won {t.good} of {plural(t.count, 'beat')}."
        text = f"You {g.score[0]}, {g.style.title} {g.score[1]}."
        if not g.practice:
            text += f" Period {g.period} of {g.rules.periods}."
        return text

    def clock_text(self):
        g = self.game
        if g.practice:
            return "There is no clock in practice."
        if g.extra:
            return "No clock. The next points win."
        return f"{plural(int(g.clock + 0.99), 'second')} left."

    def numbers_text(self):
        parts = []
        for who, name in ((0, "You"), (1, self.game.style.title)):
            t = self.game.tally[who]
            parts.append(
                f"{name}: {plural(t.takedowns, 'takedown')}, "
                f"{plural(t.reversals, 'turn')}, "
                f"{plural(t.escapes, 'escape')}, "
                f"{plural(t.holds, 'complete hold')}, "
                f"{plural(t.beats, 'beat')} won.")
        return " ".join(parts)

    def go_on_text(self):
        return ("Press Enter to go on." if self.game.state == OVER
                else "Press Space.")

    def score_line(self):
        if self.game.practice:
            return self.score_text()
        return f"{self.score_text()}   {self.clock_text()}"

    def prompt(self):
        g = self.game
        if g.choosing and not g.sides[0].changed:
            keys = "Space: control   X: resist   C: release"
            return keys + ("   Z: strong" if g.can_be_strong(0) else "")
        return {READY: "Space: start", SET: "Get ready",
                SHIFT: "Get ready", OVER: "Enter: go on"}.get(g.state, "")

    def what_to_do(self):
        g = self.game
        if g.state in (CONTEST, HOLD):
            return ("Listen to your opponent's choice. A push up: press X. "
                    "Three knocks: press C. A falling whistle: press Space.")
        if g.state == OVER:
            return "The match is over. Press Enter to go on."
        if g.state == READY:
            return "Press the Space bar to go on."
        return ("Walk with the arrow keys until you hear a double bell. Then "
                "press Space to reach. When they reach for you, step away, "
                "or press X to stand firm.")

    # ---- the sound lessons -----------------------------------------------
    def learn_items(self):
        far = COLUMNS - 1
        items = [(f"Your step in row {row + 1}", "player", "step",
                  (row, False), 0) for row in range(ROWS)]
        items += [
            ("Your step at the left edge", "player", "step", (3, False), -3),
            ("Your step at the right edge", "player", "step", (3, False), 3),
            ("Your step in the bonus zone", "player", "step", (3, True), 0),
            ("The opponent, to your right", "rival", "presence", (0, False),
             (3, far)),
            ("The opponent, to your left", "rival", "presence", (0, False),
             (-3, far)),
            ("The opponent, higher up than you", "rival", "presence",
             (2, False), 0),
            ("The opponent, lower down than you", "rival", "presence",
             (-2, False), 0),
            ("The opponent in reach, to your right", "rival", "presence",
             (0, True), (1, far)),
            ("The opponent steps closer", "rival", "rival_step", (0, 1),
             (2, far)),
            ("The opponent steps away", "rival", "rival_step", (0, -1),
             (2, far)),
            ("The opponent reaches for you", "choice", "rival_reach",
             (0.68,), (1, far)),
            ("The opponent stands firm", "rival", "rival_brace", (),
             (1, far)),
            ("You reach", "player", "my_reach", (), 0),
            ("You stand firm", "player", "my_brace", (), 0),
            ("Your reach finds nobody", "result", "my_miss", (), 0),
            ("The opponent's reach finds nobody", "result", "rival_miss", (),
             0),
            ("The contest begins, even", "result", "contest", (None,), 0),
            ("The contest begins, better for you", "result", "contest",
             (0,), 0),
            ("The contest begins, better for them", "result", "contest",
             (1,), 0),
            ("A beat of the contest: choose", "beat", "beat", (None,), 0),
            ("A beat while you have control", "beat", "beat", (0,), 0),
            ("A beat while they have control", "beat", "beat", (1,), 0),
            ("A quarter of the beat is left", "beat", "hurry", (), 0)]
        for choice, key in ((CONTROL, "X"), (RESIST, "C"),
                            (RELEASE, "Space")):
            items.append((f"They chose {choice}: {key} beats it", "choice",
                          "rival_choice", (choice,), 0))
        items.append(("They chose strong control: X beats it", "choice",
                      "rival_choice", (STRONG,), 0))
        items += [(f"You choose {choice}", "player", "my_choice",
                   (choice,), 0) for choice in COST]
        items += [(f"You win a beat. Balance {n} for you", "result",
                   "swing", (n, 0), 0) for n in (1, 2, 3)]
        items += [(f"They win a beat. Balance {n} for them", "result",
                   "swing", (-n, 1), 0) for n in (1, 2, 3)]
        items += [("You win a beat, and are even", "result", "swing",
                   (0, 0), 0),
                  ("Nobody wins the beat", "result", "even", (), 0),
                  ("You have control now", "result", "shift", (0,), 0),
                  ("They have control now", "result", "shift", (1,), 0)]
        items += [(f"Your hold: {n} of 4", "result", "hold", (0, n), 0)
                  for n in (1, 2, 3, 4)]
        items += [(f"Their hold: {n} of 4", "result", "hold", (1, n), 0)
                  for n in (1, 2, 3, 4)]
        items += [(f"Their grip gets looser: {n} left", "result", "grip",
                   (1, n), 0) for n in (2, 1)]
        items += [(f"Your grip gets looser: {n} left", "result", "grip",
                   (0, n), 0) for n in (2, 1)]
        return items + [
            ("You escape", "rival", "escape", (0,), 0),
            ("They escape", "rival", "escape", (1,), 0),
            ("You both move a square", "rival", "pushed", (0,), 0),
            ("A whistle: back to your places", "rival", "part", (), 0),
            ("1 point for you", "arcade", "points", (0, 1), 0),
            ("2 points for you", "arcade", "points", (0, 2), 0),
            ("3 points for you", "arcade", "points", (0, 3), 0),
            ("2 points for them", "arcade", "points", (1, 2), 0),
            ("The edge of the mat", "player", "edge", (), 0),
            ("The opponent is in your way", "player", "bump", (), 0),
            ("Not now: wait", "player", "locked", (), 0),
            ("Too tired for that", "player", "tired", (), 0),
            ("Your energy is low", "heart", "heart", (), 0),
            ("Get ready", "arcade", "get_set", (), 0),
            ("Go", "arcade", "go", (), 0),
            ("Ten, five, three, two or one second left", "clock", "tick", (),
             0),
            ("The end of a period", "arcade", "ring_bell", (), 0),
            ("You win the match", "arcade", "victory", (), 0),
            ("You lose the match", "arcade", "defeat", (), 0)]

    # ---- picture ---------------------------------------------------------
    def board_view(self):
        g = self.game
        return (g.state, tuple(g.score), g.period, int(g.clock + 0.99),
                g.balance, g.upper, g.count, g.grip, round(g.left * 30),
                *((s.place, s.choice, s.changed, round(s.energy),
                   round(s.reach * 30), s.brace > 0, s.stumble > 0)
                  for s in g.sides))

    def draw_board(self, surface):
        self.panel.draw(surface, self.game, ("You", self.game.style.title))


if __name__ == "__main__":
    shell.main(App)
