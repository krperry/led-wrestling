"""Rules of LED Wrestling. No sound, picture or keys here.

An abstract arcade game on a mat of 7 by 7 lights. Two sides walk, reach for
each other and then contest in beats. In each beat both make one of three
choices, which beat each other in a circle:

    control beats release, release beats resist, resist beats control

These are symbols of a game, and not holds or advice for real wrestling.
"""
import random
from dataclasses import dataclass, field

from engine import TICK, Engine, ran_out

COLUMNS = ROWS = 7
STARTS = ((1, 3), (5, 3))
MIDDLE = range(2, 5)                 # columns and rows of the bonus zone
UP, DOWN, LEFT, RIGHT = (0, 1), (0, -1), (-1, 0), (1, 0)
WAYS = (UP, DOWN, LEFT, RIGHT)

READY, SET, NEUTRAL, CONTEST, HOLD, SHIFT, SHOW, OVER = (
    "ready", "set", "neutral", "contest", "hold", "shift", "show", "over")
CONTROL, RESIST, RELEASE, STRONG = "control", "resist", "release", "strong"
CHOICES = (CONTROL, RESIST, RELEASE)
BEATS = {CONTROL: RELEASE, RELEASE: RESIST, RESIST: CONTROL}
ANSWER = {loser: winner for winner, loser in BEATS.items()}

SET_TIME, SHOW_TIME, SHIFT_TIME = 0.9, 2.4, 2.0
STEP = 0.26                          # seconds for one step
REACH = 0.4                          # a reach can be seen and heard this long
OFF_BALANCE = 0.6                    # after a reach that found nobody
BRACE, BRACE_REST = 0.9, 0.5         # a brace lasts, and must wait then
GAP = 0.45                           # between two beats, for the result
DRILL_GAP = 2.2                      # the same in practice, for the words

FULL, LOW = 100.0, 25.0
COST = {CONTROL: 12.0, RESIST: 6.0, RELEASE: 8.0, STRONG: 20.0}
REACH_COST, BRACE_COST = 6.0, 4.0
BREATH = 3.0                         # energy that every beat gives back
REST = 12.0                          # energy for a beat without a choice
WALK_REST = 9.0                      # energy for a second of walking

EDGE = 3                             # the balance that takes someone down
GRIP = 3                             # beats the lower side must win
HOLD_COUNT = 4                       # beats the upper side must win
CONTEST_LIMIT, HOLD_LIMIT = 8, 12    # beats until both are parted
TAKEDOWN, REVERSAL, ESCAPE, HELD, BONUS = 2, 2, 1, 3, 1
LAST_SECONDS = (10, 5, 3, 2, 1)
DRILLS = ("move", "reach", "contest", "top", "bottom", "lesson", "spar")


@dataclass(frozen=True)
class Level:
    beat: float                      # seconds in which both must choose
    early: float                     # when the computer chooses: from this
    late: float                      # to this part of the beat
    react: float                     # seconds before it can answer you
    wits: float                      # how often it does
    bluff: float                     # how often it changes by itself
    slow: float                      # how much longer a reach takes
    think: float                     # seconds between its steps


@dataclass(frozen=True)
class Style:
    title: str
    about: str
    weights: tuple[int, int, int]    # control, resist, release
    reach: float = 1.0               # how eagerly it reaches
    roam: float = 0.15               # how often it walks elsewhere


LEVELS = {
    "easy": Level(2.8, 0.22, 0.36, 0.90, 0.35, 0.10, 2.2, 0.75),
    "standard": Level(2.1, 0.28, 0.46, 0.65, 0.45, 0.25, 1.7, 0.55),
    "challenging": Level(1.6, 0.32, 0.54, 0.42, 0.85, 0.50, 1.4, 0.42)}
STYLES = (
    Style("Granite Joe", "stands firm and resists", (3, 5, 2), 0.7, 0.1),
    Style("Tumble Reed", "slips away whenever they can", (2, 2, 6), 0.9,
          0.35),
    Style("Big Lantern", "always goes for control", (7, 2, 1), 1.4, 0.05),
    Style("Mirror Finn", "does a bit of everything", (4, 4, 4), 1.1, 0.2))


@dataclass(frozen=True)
class Rules:
    level: str = "standard"
    style: int = 0
    advanced: bool = False           # strong control, and the bonus zone
    periods: int = 2
    seconds: float = 90.0
    pin: bool = False                # a full hold ends the match
    extra: bool = True               # after a tie, the next points win
    drill: str = ""


@dataclass
class Side:
    place: tuple[int, int]
    energy: float = FULL
    step_wait: float = 0.0
    reach: float = 0.0               # time left of a reach
    stumble: float = 0.0             # time left off balance
    brace: float = 0.0
    brace_wait: float = 0.0
    choice: str | None = None
    chosen_at: float = 0.0           # seconds into the beat
    changed: bool = False            # each beat allows one change
    strong_last: bool = False        # strong control needs a beat of rest

    @property
    def free(self) -> bool:
        return self.reach <= 0 and self.stumble <= 0


@dataclass
class Tally:
    points: int = 0
    takedowns: int = 0
    beats: int = 0                   # beats won
    lost: int = 0
    reversals: int = 0
    escapes: int = 0
    holds: int = 0


@dataclass
class Trial:
    count: int = 0
    good: int = 0


def kind(choice: str | None) -> str | None:
    return CONTROL if choice == STRONG else choice


def settle(a: str | None, b: str | None) -> int | str | None:
    """Who wins a beat: 0 or 1, nobody (None), or both come "apart"."""
    a, b = kind(a), kind(b)
    if (a == RELEASE and b in (RELEASE, None)) or (
            b == RELEASE and a is None):
        return "apart"
    if a == b:
        return None
    if a is None or b is None:       # only control gains against nothing
        return 0 if a == CONTROL else 1 if b == CONTROL else None
    return 0 if BEATS[a] == b else 1


@dataclass
class Rival:
    """The computer. It uses only what everyone can see and hear."""
    game: "Game"
    wait: float = 1.0
    noticed: bool = False            # has it thought about your reach?
    due: float = 0.0                 # when it chooses in this beat
    turn: float = 0.0                # when it changes by itself, or 0
    react: float = 1.0               # its reaction time in this beat
    seen: str | None = None          # your choice, once it has noticed it
    dice: random.Random = field(default_factory=random.Random)

    def tick(self) -> None:
        g = self.game
        me, you = g.sides[1], g.sides[0]
        if you.reach <= 0:
            self.noticed = False
        elif not self.noticed and g.reach_age(0) >= g.level.react * 0.5:
            self.noticed = True
            if g.near and self.dice.random() < g.level.wits:
                if self.dice.random() < 0.5:
                    g.brace(1)
                else:
                    self.walk(away=True)
                return
        self.wait -= TICK
        if self.wait > 0 or not me.free:
            return
        self.wait = g.level.think * self.dice.uniform(0.7, 1.3)
        if me.energy < LOW:
            if g.near:
                self.walk(away=True)
        elif g.near:
            if self.dice.random() < 0.55 * g.style.reach:
                g.reach(1)
        else:
            self.walk(away=self.dice.random() < g.style.roam)

    def walk(self, away: bool) -> None:
        g = self.game
        (x, y), other = g.sides[1].place, g.sides[0].place
        ways = [(w, (x + w[0], y + w[1])) for w in WAYS]
        ways = [(w, p) for w, p in ways if on_mat(p) and p != other]
        self.dice.shuffle(ways)

        def far(item):
            return (abs(item[1][0] - other[0]) + abs(item[1][1] - other[1]),
                    max(abs(p - 3) for p in item[1]))
        if ways:
            pick = (max(ways, key=lambda i: (far(i)[0], -far(i)[1]))
                    if away else min(ways, key=far))
            g.step(1, pick[0])

    def new_beat(self) -> None:
        level = self.game.level
        self.seen = None
        beat, chance = self.game.beat_time, self.dice.uniform
        self.due = beat * chance(level.early, level.late)
        self.react = level.react * chance(0.8, 1.3)
        self.turn = (chance(beat * 0.6, beat - 0.15)
                     if self.dice.random() < level.bluff else 0.0)

    def watch(self) -> None:
        """Choose when it is time. Later, maybe change to answer you."""
        g = self.game
        me, you = g.sides[1], g.sides[0]
        if self.due and g.beat_age >= self.due:
            self.due = 0.0
            self.choose()
        elif not self.due and you.choice and you.choice != self.seen and \
                g.beat_age - you.chosen_at >= self.react:
            self.seen = you.choice
            answer = ANSWER[kind(you.choice)]
            if settle(you.choice, me.choice) == 0 and not me.changed and \
                    COST[answer] <= me.energy and \
                    self.dice.random() < g.level.wits:
                g.choose(1, answer)
        elif self.turn and g.beat_age >= self.turn:
            self.turn = 0.0          # not what the first choice promised
            if me.choice and not me.changed and \
                    settle(you.choice, me.choice) != 1:
                other = ANSWER[ANSWER[kind(me.choice)]]
                if COST[other] <= me.energy:
                    g.choose(1, other)

    def choose(self) -> None:
        """Its choice in this beat. It answers you if you were early."""
        g = self.game
        me, you = g.sides[1], g.sides[0]
        energy = me.energy
        weights = list(g.style.weights)
        if g.state == HOLD and g.upper == 1:
            weights[0] += 2
            weights[2] = max(0, weights[2] - 2)
        pick = self.dice.choices(CHOICES, weights)[0]
        seen = you.choice and g.beat_age - you.chosen_at >= self.react
        if seen:
            self.seen = you.choice
        if seen and self.dice.random() < g.level.wits:
            pick = ANSWER[kind(you.choice)]
        elif energy < 40 and self.dice.random() < 0.6:
            return                   # it rests, and that is public too
        if pick == CONTROL and g.can_be_strong(1) and energy > 45 \
                and self.dice.random() < 0.25:
            pick = STRONG
        g.choose(1, pick)


def on_mat(place: tuple[int, int]) -> bool:
    return 0 <= place[0] < COLUMNS and 0 <= place[1] < ROWS


class Game(Engine):
    LEVELS, STYLES = LEVELS, STYLES

    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.seed = rules, seed
        self.level, self.style = LEVELS[rules.level], STYLES[rules.style]
        self.sides = [Side(place) for place in STARTS]
        self.tally = [Tally(), Tally()]
        self.trial = Trial()
        self.rival = Rival(self, dice=random.Random(seed))
        self.state, self.timer = READY, 0.0
        self.period, self.clock = 1, rules.seconds
        self.extra = False
        self.winner: int | None = None
        self.held: tuple | None = None       # the arrow that is down
        self.tapped: tuple | None = None
        self.balance = 0                     # +3 to you, -3 to the rival
        self.upper: int | None = None        # who has control in a hold
        self.count = 0                       # beats of the hold
        self.grip = GRIP
        self.beats = 0                       # in this contest or hold
        self.left = 0.0                      # time left in this beat
        self.gap = 0.0                       # time left between two beats
        self.next_state = ""                 # after a shift or a lesson
        self.shown: set[str] = set()         # what the lesson has told
        if rules.drill in ("reach", "contest", "top", "bottom"):
            self.stand_together()

    # ---- what is public --------------------------------------------------
    @property
    def score(self) -> list[int]:
        return [side.points for side in self.tally]

    @property
    def practice(self) -> bool:
        return bool(self.rules.drill)

    @property
    def distance(self) -> int:
        a, b = (side.place for side in self.sides)
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

    @property
    def near(self) -> bool:
        """Can they reach each other? Only side by side or up and down."""
        a, b = (side.place for side in self.sides)
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1

    @property
    def beat_time(self) -> float:
        return 4.0 if self.rules.drill == "lesson" else self.level.beat

    @property
    def beat_age(self) -> float:
        return self.beat_time - self.left

    @property
    def choosing(self) -> bool:
        return self.state in (CONTEST, HOLD) and self.gap <= 0

    def reach_time(self) -> float:
        return REACH * self.level.slow

    def reach_age(self, who: int) -> float:
        return self.reach_time() - self.sides[who].reach

    def can_be_strong(self, who: int) -> bool:
        return self.rules.advanced and not self.sides[who].strong_last

    def legal(self) -> list[str]:
        """What you may do now, for the status key."""
        if self.state == NEUTRAL:
            return ["walk", "reach" if self.near else "", "brace"]
        side = self.sides[0]
        if self.choosing and not side.changed:
            return [c for c in (*CHOICES, STRONG)
                    if c != side.choice and COST[c] <= self.sides[0].energy
                    and (c != STRONG or self.can_be_strong(0))]
        return []

    # ---- the clock -------------------------------------------------------
    def tick(self) -> None:
        if self.state == SET:
            self.timer -= TICK
            if ran_out(self.timer):
                self.start_play()
        elif self.state == SHOW:
            self.timer -= TICK
            if ran_out(self.timer):
                self.set_up()
        elif self.state == SHIFT:
            self.timer -= TICK
            if ran_out(self.timer):
                self.enter(self.next_state)
        elif self.state == NEUTRAL:
            self.run_neutral()
            if self.state == NEUTRAL:
                self.run_clock()
        elif self.state in (CONTEST, HOLD):
            self.run_beat()
            if self.state in (CONTEST, HOLD):
                self.run_clock()

    def run_clock(self) -> None:
        if self.practice or self.extra:
            return
        before, self.clock = self.clock, max(0.0, self.clock - TICK)
        for second in LAST_SECONDS:
            if before > second >= self.clock:
                self.tell("time", second)
        # A beat or a reach that has begun may still be finished.
        busy = self.choosing or any(s.reach > 0 for s in self.sides)
        if ran_out(self.clock) and not busy:
            self.end_period()

    # ---- starting --------------------------------------------------------
    def begin(self) -> None:
        if self.state != READY:
            return
        if self.next_state:                  # the lesson goes on
            state, self.next_state = self.next_state, ""
            self.enter(state)
        else:
            self.set_up()

    def set_up(self) -> None:
        self.state, self.timer = SET, SET_TIME
        for side, place in zip(self.sides, STARTS):
            side.place = place
        self.stop_moves()
        self.balance, self.upper, self.count = 0, None, 0
        if self.rules.drill in ("reach", "contest", "top", "bottom"):
            self.stand_together()
        self.tell("set")

    def stand_together(self) -> None:
        self.sides[0].place, self.sides[1].place = (2, 3), (3, 3)

    def stop_moves(self) -> None:
        self.tapped = None
        for side in self.sides:
            side.reach = side.stumble = side.brace = side.brace_wait = 0.0
            side.step_wait, side.choice = 0.0, None
            side.strong_last = False

    def start_play(self) -> None:
        drill = self.rules.drill
        self.tell("go")
        self.rival.wait = 0.4 + self.level.think
        if drill == "contest":
            self.enter(CONTEST)
        elif drill in ("top", "bottom"):
            self.upper = 0 if drill == "top" else 1
            self.enter(HOLD)
        else:
            self.state = NEUTRAL

    def enter(self, state: str) -> None:
        """A contest or a hold begins, with its first beat."""
        if self.rules.drill == "lesson":
            part = state if state == CONTEST else (
                "top" if self.upper == 0 else "bottom")
            if part not in self.shown:       # first tell how it works
                self.shown.add(part)
                self.state, self.next_state = READY, state
                self.tell("lesson", part)
                return
        self.state = state
        self.beats = self.count = 0
        self.grip = GRIP
        self.stop_moves()
        self.new_beat()

    # ---- walking and reaching --------------------------------------------
    def hold(self, way: tuple | None) -> None:
        """An arrow goes down, or None when all are up."""
        self.held = way
        if way is None:
            return
        if self.state in (CONTEST, HOLD, SHIFT):
            self.tell("not now")
            return
        if self.state == NEUTRAL and self.sides[0].step_wait > 0:
            self.tapped = way
        else:
            self.step(0, way)

    def step(self, who: int, way: tuple) -> bool:
        side, other = self.sides[who], self.sides[1 - who]
        if self.state != NEUTRAL or side.step_wait > 0 or not side.free:
            return False
        place = side.place[0] + way[0], side.place[1] + way[1]
        if not on_mat(place) or place == other.place:
            self.tell("edge" if not on_mat(place) else "bump", who)
            side.step_wait = STEP
            return False
        side.place, side.step_wait, side.brace = place, STEP, 0.0
        self.tell("step", who, place)
        return True

    def reach(self, who: int) -> bool:
        side = self.sides[who]
        if self.state != NEUTRAL:
            return False
        if not side.free:
            self.tell("busy", who)
        elif not self.near:
            self.tell("too far", who)
        elif side.energy < REACH_COST:
            self.tell("tired", who)
        else:
            side.energy -= REACH_COST
            side.brace = 0.0
            side.reach = self.reach_time()
            self.tell("reach", who, round(side.reach, 3))
            return True
        return False

    def brace(self, who: int) -> bool:
        """Stand firm. A reach that meets a brace gives you the better of
        it."""
        side = self.sides[who]
        if self.state != NEUTRAL:
            return False
        if not side.free or side.brace > 0 or side.brace_wait > 0:
            self.tell("busy", who)
        elif side.energy < BRACE_COST:
            self.tell("tired", who)
        else:
            side.energy -= BRACE_COST
            side.brace = BRACE
            self.tell("brace", who)
            return True
        return False

    def run_neutral(self) -> None:
        if self.sides[0].step_wait <= TICK / 2:
            way, self.tapped = self.tapped or self.held, None
            if way:
                self.step(0, way)
        if self.rules.drill not in ("move", "reach"):
            self.rival.tick()
        landed = []
        for who, side in enumerate(self.sides):
            side.energy = min(FULL, side.energy + WALK_REST * TICK)
            side.step_wait = max(0.0, side.step_wait - TICK)
            side.stumble = max(0.0, side.stumble - TICK)
            side.brace_wait = max(0.0, side.brace_wait - TICK)
            if side.brace > 0:
                side.brace -= TICK
                if ran_out(side.brace):
                    side.brace, side.brace_wait = 0.0, BRACE_REST
            if side.reach > 0:
                side.reach -= TICK
                if ran_out(side.reach):
                    side.reach = 0.0
                    landed.append(who)
        if not landed:
            return
        if not self.near:
            for who in landed:
                self.sides[who].stumble = OFF_BALANCE
                self.tell("reach missed", who)
            return
        # Both at once: even. A brace: better for the one who braced.
        first = landed[0]
        if len(landed) == 2 or self.sides[1 - first].reach > 0:
            better = None
        elif self.sides[1 - first].brace > 0:
            better = 1 - first
        else:
            better = first
        self.balance = 0 if better is None else 1 - 2 * better
        self.stop_moves()
        self.tell("contest", better)
        self.state, self.timer = SHIFT, 1.0
        self.next_state = CONTEST

    # ---- beats -----------------------------------------------------------
    def new_beat(self) -> None:
        self.beats += 1
        self.left, self.gap = self.beat_time, 0.0
        for side in self.sides:
            side.choice, side.changed = None, False
        self.rival.new_beat()
        self.tell("beat", self.upper, round(self.left, 3))

    def choose(self, who: int, choice: str) -> bool:
        """A choice in this beat. It is public at once.

        Each side may change it once. The new one costs energy too.
        """
        side = self.sides[who]
        if not self.choosing or side.changed or side.choice == choice:
            self.tell("busy", who)
        elif choice == STRONG and not self.can_be_strong(who):
            self.tell("busy", who)
        elif COST[choice] > side.energy:
            self.tell("tired", who)
        else:
            side.energy -= COST[choice]
            side.changed = side.choice is not None
            side.choice, side.chosen_at = choice, self.beat_age
            self.tell("choice", who, choice)
            return True
        return False

    def run_beat(self) -> None:
        if self.gap > 0:
            self.gap -= TICK
            if ran_out(self.gap):
                self.new_beat()
            return
        self.left -= TICK
        self.rival.watch()
        if ran_out(self.left):
            self.end_beat()

    def end_beat(self) -> None:
        self.left = 0.0
        choices = [side.choice for side in self.sides]
        won = settle(*choices)
        for side in self.sides:
            back = BREATH + (0 if side.choice else REST)
            side.energy = min(FULL, side.energy + back)
            side.strong_last = side.choice == STRONG
        self.gap = DRILL_GAP if self.practice and \
            self.rules.drill != "spar" else GAP
        if self.practice and self.rules.drill != "spar":
            self.trial.count += 1
            self.trial.good += won == 0
            self.tell("judged", *choices, won)
        if won == "apart":
            self.come_apart(choices)
        elif won is None:
            self.tell("even")
        else:
            self.tally[won].beats += 1
            self.tally[1 - won].lost += 1
            strong = 2 if choices[won] == STRONG else 1
            if self.state == CONTEST:
                self.win_contest_beat(won, choices[won], strong)
            else:
                self.win_hold_beat(won, choices, strong)
        limit = CONTEST_LIMIT if self.state == CONTEST else HOLD_LIMIT
        if self.state in (CONTEST, HOLD) and self.beats >= limit \
                and not self.practice:
            self.part("too long")

    def come_apart(self, choices: list) -> None:
        """Someone let go, and nobody held on."""
        lower = None if self.upper is None else 1 - self.upper
        if lower is not None and choices[lower] == RELEASE:
            self.tally[lower].escapes += 1
            self.give(lower, ESCAPE, "escape")
            self.part("escape")
        else:
            self.part("apart")

    def win_contest_beat(self, won: int, choice: str, strong: int) -> None:
        way = 1 - 2 * won
        self.balance = max(-EDGE, min(EDGE, self.balance + way * strong))
        self.tell("swing", self.balance, won)
        if abs(self.balance) == EDGE:
            self.take_down(won)
        elif kind(choice) == CONTROL and not self.practice:
            self.push(won)

    def push(self, won: int) -> None:
        """Control moves both one square. Off the mat, it starts again."""
        a, b = self.sides[won], self.sides[1 - won]
        x, y = b.place[0] - a.place[0], b.place[1] - a.place[1]
        place = b.place[0] + x, b.place[1] + y
        if not on_mat(place):
            self.part("off the mat")
            return
        a.place, b.place = b.place, place
        self.tell("pushed", won)

    def take_down(self, won: int) -> None:
        self.tally[won].takedowns += 1
        points = TAKEDOWN
        if self.rules.advanced and all(
                at in MIDDLE for at in self.sides[won].place):
            points += BONUS
        self.upper = won
        self.give(won, points, "takedown")
        self.shift()

    def win_hold_beat(self, won: int, choices: list, strong: int) -> None:
        if won == self.upper:
            self.count = min(HOLD_COUNT, self.count + strong)
            self.tell("hold", won, self.count)
            if self.count == HOLD_COUNT:
                self.tally[won].holds += 1
                self.give(won, HELD, "held")
                if self.rules.pin and not self.practice:
                    self.end_match(won, "held")
                else:
                    self.part("held")
            return
        lost = 2 if choices[self.upper] == STRONG else 1
        self.count = 0
        self.grip = max(0, self.grip - max(strong, lost))
        self.tell("grip", self.upper, self.grip)
        if self.grip:
            return
        if choices[won] == RELEASE:
            self.tally[won].escapes += 1
            self.give(won, ESCAPE, "escape")
            self.part("escape")
        else:
            self.tally[won].reversals += 1
            self.upper = won
            self.give(won, REVERSAL, "reversal")
            self.shift()

    def shift(self) -> None:
        """Someone new has control. A moment to understand it."""
        if self.state == OVER:
            return
        if self.rules.drill not in ("", "lesson", "spar"):
            self.part("done")
            return
        self.state, self.timer = SHIFT, SHIFT_TIME
        self.next_state = HOLD
        self.stop_moves()
        self.tell("shift", self.upper)

    def part(self, why: str) -> None:
        """Both go back to their places."""
        if self.state == OVER:
            return
        self.state, self.timer = SHOW, SHOW_TIME
        self.stop_moves()
        self.tell("part", why)

    # ---- points and the end ----------------------------------------------
    def give(self, who: int, points: int, why: str) -> None:
        self.tally[who].points += points
        self.tell("points", who, points, why)
        if self.extra:
            self.end_match(who)

    def end_period(self) -> None:
        a, b = self.score
        self.tell("period", self.period, a, b)
        self.stop_moves()
        if self.period < self.rules.periods:
            self.period += 1
            self.clock = self.rules.seconds
            for side in self.sides:
                side.energy = FULL
            self.state, self.next_state = READY, ""
        elif a == b and self.rules.extra:
            self.extra = True
            for side in self.sides:
                side.energy = FULL
            self.state, self.next_state = READY, ""
            self.tell("extra")
        else:
            self.end_match(None if a == b else int(b > a))

    def end_match(self, winner: int | None, how: str = "") -> None:
        if self.state == OVER:
            return
        self.state, self.winner = OVER, winner
        self.tell("over", winner, how)
