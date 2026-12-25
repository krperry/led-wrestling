"""The rules, with no window, sound or real clock."""
import random

import pytest
from helpers import ROOT                                       # noqa: F401

from engine import TICK
from game import (ANSWER, BRACE, CHOICES, CONTEST, CONTEST_LIMIT, CONTROL,
                  COST, DOWN, EDGE, FULL, GAP, GRIP, HOLD, HOLD_COUNT,
                  HOLD_LIMIT, LEFT, LEVELS, NEUTRAL, OFF_BALANCE, OVER,
                  READY, RELEASE, RESIST, RIGHT, SET_TIME, SHIFT, SHOW,
                  SHOW_TIME, STARTS, STEP, STRONG, STYLES, UP, Game, Rules,
                  kind, settle)


class Still:
    """A rival who does nothing."""
    wait = 0.0

    def tick(self): ...
    def watch(self): ...
    def new_beat(self): ...


def match(together=False, seed=1, **rules):
    """A match that is on, against someone who does nothing."""
    game = Game(Rules(**rules), seed)
    game.rival = Still()
    game.begin()
    game.update(SET_TIME)
    if together:
        game.stand_together()
    game.take_events()
    return game


def contest(upper=None, **rules):
    game = match(True, **rules)
    game.upper = upper
    game.enter(CONTEST if upper is None else HOLD)
    game.take_events()
    return game


def beat(game, mine, theirs):
    """One whole beat with these choices, and the pause after it."""
    for who, choice in enumerate((mine, theirs)):
        if choice:
            assert game.choose(who, choice)
    game.update(game.left + TICK)
    events = game.take_events()
    if game.state in (CONTEST, HOLD):
        game.update(game.gap + TICK)
    return events


def names(events):
    return [event[0] for event in events]


# ---- the circle of choices -----------------------------------------------
def test_every_pair_of_choices():
    assert settle(CONTROL, RELEASE) == settle(RESIST, CONTROL) == 0
    assert settle(RELEASE, RESIST) == 0
    for a in (*CHOICES, None):
        assert settle(a, a) == ("apart" if a == RELEASE else None)
        for b in (*CHOICES, None):
            there, back = settle(a, b), settle(b, a)
            if there in (0, 1):
                assert back == 1 - there
            else:
                assert back == there
    assert settle(CONTROL, None) == 0 and settle(RESIST, None) is None
    assert settle(RELEASE, None) == "apart"
    assert kind(STRONG) == CONTROL and settle(STRONG, RESIST) == 1
    assert all(settle(ANSWER[c], c) == 0 for c in CHOICES)


# ---- walking and reaching ------------------------------------------------
def test_walking_bumping_and_the_edge():
    game = match()
    x, y = game.sides[0].place
    game.hold(RIGHT)
    game.update(STEP + TICK)
    assert game.sides[0].place == (x + 2, y)
    game.hold(None)
    game.stand_together()
    game.update(1)
    before = game.sides[0].place
    game.hold(RIGHT)
    assert game.sides[0].place == before and ("bump", 0) in game.events
    game.hold(None)
    game.sides[0].place = 0, 0
    game.update(1)
    game.hold(LEFT)
    assert ("edge", 0) in game.events and game.state == NEUTRAL


def test_reaching_only_side_by_side():
    for place, near in (((3, 3), True), ((2, 4), True), ((3, 4), False),
                        ((4, 3), False)):
        game = match()
        game.sides[0].place, game.sides[1].place = (2, 3), place
        assert game.reach(0) == near
        assert ("too far" in names(game.events)) != near


def test_a_reach_takes_its_time_and_starts_a_contest():
    game = match(True)
    game.reach(0)
    game.update(game.reach_time() - 2 * TICK)
    assert game.state == NEUTRAL
    game.update(3 * TICK)
    assert game.state == SHIFT and ("contest", 0) in game.events
    assert game.balance == 1
    game.update(1.1)
    assert game.state == CONTEST and game.choosing


def test_stepping_away_from_a_reach():
    game = match(True)
    game.reach(1)
    game.update(0.2)
    game.hold(LEFT)
    game.hold(None)
    game.update(game.reach_time())
    assert ("reach missed", 1) in game.events and game.state == NEUTRAL
    assert game.sides[1].stumble > 0 and not game.reach(1)
    game.update(OFF_BALANCE)
    assert game.sides[1].free


def test_a_brace_turns_the_better_start_round():
    game = match(True)
    game.reach(1)
    game.update(game.reach_time() - 0.2)
    game.brace(0)
    game.update(0.3)
    assert ("contest", 0) in game.events and game.balance == 1
    game = match(True)
    game.brace(0)
    game.update(BRACE + 2 * TICK)
    assert not game.sides[0].brace and not game.brace(0)


def test_two_reaches_at_once_are_even():
    for gap in (0.0, 0.1):
        game = match(True)
        game.reach(0)
        game.update(gap)
        game.reach(1)
        game.update(1)
        assert ("contest", None) in game.events and game.balance == 0


# ---- beats ---------------------------------------------------------------
def test_a_beat_lasts_its_time_and_a_pause_follows():
    game = contest()
    game.update(game.beat_time - 2 * TICK)
    assert game.choosing
    game.update(3 * TICK)
    assert not game.choosing and game.gap > 0
    assert not game.choose(0, CONTROL)
    game.update(GAP)
    assert game.choosing and game.beats == 2


def test_each_side_may_change_once_and_pays_again():
    game = contest()
    assert game.choose(0, CONTROL)
    assert not game.choose(0, CONTROL)       # that is no change
    assert game.choose(0, RESIST)
    assert not game.choose(0, RELEASE)
    assert game.sides[0].energy == FULL - COST[CONTROL] - COST[RESIST]
    assert game.sides[0].choice == RESIST
    beat(game, None, None)
    assert game.sides[0].choice is None and game.choose(0, RELEASE)


def test_it_does_not_matter_who_chooses_first():
    for order in ((0, 1), (1, 0)):
        game = contest()
        for who in order:
            game.choose(who, (CONTROL, RELEASE)[who])
            game.update(0.1)
        game.update(game.left + TICK)
        assert game.balance == 1


def test_a_beat_without_a_choice_gives_rest():
    game = contest()
    game.sides[0].energy = 0.0
    assert not game.choose(0, RESIST)
    beat(game, None, RESIST)
    assert game.sides[0].energy == 15.0      # enough to choose again
    assert game.choose(0, CONTROL)


def test_balance_takes_someone_down():
    for who in (0, 1):
        game = contest()
        pair = (RELEASE, RESIST) if who == 0 else (RESIST, RELEASE)
        for n in range(1, EDGE + 1):
            events = beat(game, *pair)
            assert ("swing", n if who == 0 else -n, who) in events
        assert ("points", who, 2, "takedown") in events
        assert game.score[who] == 2 and game.state == SHIFT
        game.update(2.1)
        assert game.state == HOLD and game.upper == who


def test_control_pushes_and_the_edge_of_the_mat_parts_both():
    game = contest()
    game.sides[0].place, game.sides[1].place = (4, 3), (5, 3)
    beat(game, CONTROL, RELEASE)
    assert [s.place for s in game.sides] == [(5, 3), (6, 3)]
    events = beat(game, CONTROL, RELEASE)
    assert ("part", "off the mat") in events and game.score == [0, 0]
    game.update(SHOW_TIME + SET_TIME + 0.1)
    assert game.state == NEUTRAL and game.balance == 0
    assert [s.place for s in game.sides] == list(STARTS)


def test_letting_go_together_or_against_nothing():
    for pair in ((RELEASE, None), (None, RELEASE), (RELEASE, RELEASE)):
        game = contest()
        assert ("part", "apart") in beat(game, *pair)
        assert game.score == [0, 0]


def test_a_contest_without_a_winner_ends():
    game = contest()
    for _ in range(CONTEST_LIMIT):
        assert game.state == CONTEST
        events = beat(game, None, None)
    assert ("part", "too long") in events


# ---- the hold ------------------------------------------------------------
@pytest.mark.parametrize("upper", [0, 1])
def test_a_complete_hold(upper):
    game = contest(upper=upper)
    pair = (RELEASE, RESIST) if upper == 0 else (RESIST, RELEASE)
    for n in range(1, HOLD_COUNT + 1):
        events = beat(game, *pair)
        assert ("hold", upper, n) in events
    assert ("points", upper, 3, "held") in events
    assert game.score[upper] == 3 and game.state == SHOW


def test_a_complete_hold_can_end_the_match():
    game = contest(upper=1, pin=True)
    for _ in range(HOLD_COUNT):
        beat(game, RESIST, RELEASE)
    assert game.state == OVER and game.winner == 1


def test_the_lower_side_breaks_the_hold():
    game = contest(upper=1)
    beat(game, RESIST, RELEASE)
    assert game.count == 1
    events = beat(game, RESIST, CONTROL)
    assert ("grip", 1, 2) in events and game.count == 0


@pytest.mark.parametrize("last, theirs, why, points, state", [
    (RELEASE, RESIST, "escape", 1, SHOW),
    (CONTROL, RELEASE, "reversal", 2, SHIFT),
    (RESIST, CONTROL, "reversal", 2, SHIFT)])
def test_ways_out_of_a_hold(last, theirs, why, points, state):
    game = contest(upper=1)
    for _ in range(GRIP - 1):
        beat(game, RESIST, CONTROL)
    events = beat(game, last, theirs)
    assert ("points", 0, points, why) in events
    assert game.state == state
    if why == "reversal":
        game.update(2.1)
        assert game.state == HOLD and game.upper == 0
        assert (game.grip, game.count) == (GRIP, 0)


def test_letting_go_in_a_hold():
    game = contest(upper=1)
    beat(game, RELEASE, None)
    assert game.score == [1, 0]              # an escape
    game = contest(upper=1)
    beat(game, None, RELEASE)
    assert game.score == [0, 0] and game.state == SHOW


def test_a_hold_without_a_winner_ends():
    game = contest(upper=0)
    for _ in range(HOLD_LIMIT):
        assert game.state == HOLD
        beat(game, None, None)
    assert game.state == SHOW


# ---- the advanced moves --------------------------------------------------
def test_strong_control():
    assert not contest().choose(0, STRONG)
    game = contest(advanced=True)
    beat(game, STRONG, RELEASE)
    assert game.balance == 2
    assert not game.choose(0, STRONG)        # not twice in a row
    beat(game, None, None)
    assert game.choose(0, STRONG)
    game = contest(upper=0, advanced=True)
    beat(game, STRONG, RESIST)
    assert game.grip == GRIP - 2


def test_the_bonus_zone():
    for place, points in (((2, 3), 3), ((0, 3), 2)):
        game = contest(advanced=True)
        for _ in range(EDGE):
            game.sides[0].place = place
            game.sides[1].place = place[0] + 1, 3
            beat(game, RELEASE, RESIST)
        assert game.score == [points, 0]


# ---- time and the end ----------------------------------------------------
def test_periods_and_the_end():
    game = match()
    game.tally[0].points = 3
    game.sides[0].energy, game.clock = 20.0, 0.0
    game.update(0.02)
    assert game.state == READY and game.period == 2
    assert game.clock == 90.0 and game.sides[0].energy == FULL
    game.begin()
    game.update(SET_TIME)
    game.clock = 0.0
    game.update(0.02)
    assert game.state == OVER and game.winner == 0


def test_a_beat_that_has_begun_may_be_finished():
    game = contest()
    game.period, game.clock, game.balance = 2, 0.05, 2
    game.choose(0, RELEASE)
    game.choose(1, RESIST)
    game.update(game.left + 0.1)
    assert game.score == [2, 0]


def test_after_a_tie_the_next_points_win():
    game = match()
    game.period, game.clock = 2, 0.0
    game.update(0.02)
    assert game.extra and game.state == READY
    game.begin()
    game.update(SET_TIME + 100)
    assert game.state == NEUTRAL
    game.give(1, 1, "escape")
    assert game.state == OVER and game.winner == 1
    game = match(extra=False)
    game.period, game.clock = 2, 0.0
    game.update(0.02)
    assert game.state == OVER and game.winner is None


def test_nothing_works_in_the_wrong_part_of_a_match():
    game = Game(Rules(), 1)
    assert not game.reach(0) and not game.brace(0)
    assert not game.choose(0, CONTROL)
    game = contest()
    before = game.sides[0].place
    game.hold(UP)
    game.update(0.5)
    assert game.sides[0].place == before and ("not now",) in game.events
    assert not game.reach(0) and not game.brace(0)
    game.hold(None)
    game = match(True)
    assert not game.choose(0, CONTROL)


# ---- the computer --------------------------------------------------------
def play(game, seed, seconds):
    dice = random.Random(seed)
    for _ in range(round(seconds / TICK)):
        if game.state == READY:
            game.begin()
        if dice.random() < 0.05:
            what = dice.randrange(9)
            if what < 4:
                game.hold((UP, DOWN, LEFT, RIGHT)[what])
                game.hold(None)
            elif game.state == NEUTRAL:
                (game.reach if what < 7 else game.brace)(0)
            elif game.choosing:
                game.choose(0, (*CHOICES, STRONG, RESIST)[what - 4])
        game.update(TICK)
        yield game


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("style", range(len(STYLES)))
def test_whole_matches_keep_the_rules_and_end(level, style):
    game = Game(Rules(level, style, advanced=True), style)
    did = set()
    for game in play(game, style, 1500):
        a, b = game.sides
        assert a.place != b.place
        assert all(0 <= at < 7 for s in (a, b) for at in s.place)
        assert all(0 <= s.energy <= FULL for s in (a, b))
        assert abs(game.balance) <= EDGE and 0 <= game.count <= HOLD_COUNT
        did |= {e[0] for e in game.take_events()
                if len(e) > 1 and e[1] == 1}
        if game.state == OVER:
            break
    assert game.state == OVER and {"step", "reach", "choice"} <= did


def test_the_computer_answers_only_after_its_reaction_time():
    answered = 0
    for seed in range(60):
        game = Game(Rules("challenging", 3), seed)
        game.stand_together()
        game.enter(CONTEST)
        while not game.sides[1].choice:
            game.update(TICK)
        game.take_events()
        game.choose(0, ANSWER[kind(game.sides[1].choice)])
        start = game.beat_age
        while game.choosing and not game.sides[1].changed:
            game.update(TICK)
        if game.choosing and settle(game.sides[0].choice,
                                    game.sides[1].choice) == 1:
            answered += 1
            assert game.beat_age - start > 0.1
    assert answered > 10


def test_the_same_presses_and_seed_give_the_same_match():
    logs = []
    for rate in (1, 3):
        game, log = Game(Rules(style=3, advanced=True), 9), []
        for step in range(3000):
            if game.state == READY:
                game.begin()
            if step % 20 == 0:
                game.reach(0) if game.state == NEUTRAL else \
                    game.choose(0, CHOICES[step // 20 % 3])
            for _ in range(3 // rate):
                game.update(TICK * rate)
            log += game.take_events()
        logs.append(log)
    assert logs[0] == logs[1] and len(logs[0]) > 50


# ---- practice ------------------------------------------------------------
def test_practice_has_no_clock_and_no_end():
    for drill in ("move", "reach", "contest", "top", "bottom", "lesson",
                  "spar"):
        game = Game(Rules("easy", drill=drill), 1)
        for game in play(game, 1, 150):
            assert game.state != OVER
        assert game.clock == 90.0 and game.period == 1


def test_the_lesson_stops_before_each_new_part():
    game = Game(Rules("easy", drill="lesson"), 1)
    game.rival = Still()
    game.begin()
    game.update(SET_TIME)
    game.stand_together()
    game.reach(0)
    game.update(3)
    assert game.state == READY and ("lesson", CONTEST) in game.events
    game.begin()
    assert game.state == CONTEST
    while game.state == CONTEST:
        beat(game, RELEASE, RESIST)
    game.update(3)
    assert game.state == READY and game.events[-1] == ("lesson", "top")
    game.begin()
    assert game.state == HOLD and game.upper == 0
