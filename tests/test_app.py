"""Keys, sounds and words, and a player who only listens."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from game import (ANSWER, CONTEST, CONTROL, FULL, HOLD, LEVELS, NEUTRAL,
                  OVER, READY, RELEASE, RESIST, SET_TIME, STRONG, STYLES,
                  Rules, kind)
from test_game import Still


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(), seed=1)
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def go(app, together=True, **rules):
    if rules:
        app.start(Rules(**rules), seed=1)
    app.game.rival = Still()
    press(app, pygame.K_SPACE)
    run_for(app, SET_TIME + 0.02)
    assert app.game.state == NEUTRAL
    if together:
        app.game.stand_together()
    app.played.clear()


def into(app, upper=None, **rules):
    app.start(Rules(**rules), seed=1)
    go(app)
    app.game.upper = upper
    app.game.enter(CONTEST if upper is None else HOLD)
    app.show_events()


# ---- keys ----------------------------------------------------------------
def test_reaching_by_keyboard(app):
    assert "Granite Joe, who stands firm" in app.spoken[-1]
    go(app, together=False)
    press(app, pygame.K_SPACE)
    assert heard(app, "my_miss") and app.game.state == NEUTRAL
    app.key(pygame.K_RIGHT)
    run_for(app, 1)
    app.key_up(pygame.K_RIGHT)
    assert len(heard(app, "step")) == 3 and heard(app, "bump")
    press(app, pygame.K_SPACE)
    run_for(app, 2)
    assert app.game.state == CONTEST
    assert heard(app, "contest") == [("result", "contest", 0)]
    assert heard(app, "beat") == [("beat", "beat", None)]


def test_each_key_is_the_same_choice_in_every_phase(app):
    for upper in (None, 0, 1):
        for key, choice in main.CHOICE_KEYS.items():
            into(app, upper, advanced=True)
            press(app, key)
            assert app.game.sides[0].choice == choice
            assert heard(app, "my_choice")[-1][2] == choice


def test_keys_of_another_phase_answer_with_a_sound(app):
    go(app)
    press(app, pygame.K_c)
    assert heard(app, "not_now")
    app.played.clear()
    press(app, pygame.K_z)
    assert heard(app, "not_now") and app.game.sides[0].energy == FULL
    into(app)
    app.played.clear()
    press(app, pygame.K_UP)
    assert heard(app, "not_now")


def test_a_held_space_bar_does_not_choose(app):
    """The press that reached is not a choice in the contest."""
    go(app)
    app.key(pygame.K_SPACE)
    run_for(app, 2.5)
    assert app.game.state == CONTEST and app.game.sides[0].choice is None
    app.key_up(pygame.K_SPACE)
    assert app.game.sides[0].choice is None


def test_an_arrow_held_through_a_contest_is_forgotten_if_let_go(app):
    go(app)
    app.key(pygame.K_LEFT)
    into(app)
    app.key_up(pygame.K_LEFT)
    assert app.game.held is None


def test_stopping_freezes_the_beat(app):
    into(app)
    run_for(app, 0.5)
    left = app.game.left
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    run_for(app, 5)
    assert app.page == "Game menu" and app.game.left == left


def test_asking_never_changes_the_match(app):
    into(app)
    app.game.balance = -2
    app.game.sides[1].choice = CONTROL
    words = {pygame.K_s: "You 0, Granite Joe 0. Period 1 of 2.",
             pygame.K_d: "Granite Joe: 1 column right. In reach.",
            pygame.K_l: "Granite Joe: 1 column right. In reach.",
             pygame.K_e: "Your energy: 100 of 100. Granite Joe: 100. "
                         "Balance: 2 for Granite Joe.",
             pygame.K_g: "The contest. They chose control. Space is "
                         "control, X is resist, C is release.",
            pygame.K_p: "The contest. They chose control. Space is "
                         "control, X is resist, C is release.",
             pygame.K_t: "90 seconds left.",
             pygame.K_k: "You: 0 takedowns"}
    for key, start in words.items():
        before = app.board_view(), app.game.ticks
        press(app, key)
        assert app.spoken[-1].startswith(start), app.spoken[-1]
        assert (app.board_view(), app.game.ticks) == before
    into(app, 1)
    press(app, pygame.K_e)
    assert app.spoken[-1].endswith(
        "Granite Joe has control. Hold: 0 of 4. Grip: 3 of 3.")


# ---- sounds --------------------------------------------------------------
def test_a_reach_sounds_as_long_as_it_lasts(app):
    for level in LEVELS:
        go(app, level=level)
        app.game.reach(1)
        app.show_events()
        seconds = heard(app, "rival_reach")[0][2]
        length = app.sound("rival_reach", seconds).get_length()
        assert length == pytest.approx(app.game.sides[1].reach, abs=0.03)
        app.played.clear()
        run_for(app, seconds - 0.03)
        assert not app.played                # and nothing hides it


def test_a_choice_sounds_only_once_it_is_made(app):
    app.start(Rules("easy", 3), seed=4)
    app.game.stand_together()
    app.game.enter(CONTEST)
    app.played.clear()
    while not app.game.sides[1].choice:
        assert not heard(app, "rival_choice")
        app.update(0.01)
    assert heard(app, "rival_choice")[0][2] == app.game.sides[1].choice


def test_the_sounds_that_matter_differ_in_mono(app):
    app.chosen["Speakers"] = "mono"

    def wave(name, *details, side=0):
        return pygame.sndarray.array(app.sound(
            name, *details, side=side, reach=6)).tobytes()
    choices = {wave("rival_choice", c) for c in main.COST}
    beats = {wave("beat", upper) for upper in (None, 0, 1)}
    places = {wave("presence", above, False, side=side)
              for above in (-2, 0, 2) for side in (-3, 0, 3)}
    swings = {wave("swing", n, int(n < 0)) for n in range(-3, 4)}
    assert [len(s) for s in (choices, beats, places, swings)] == [
        4, 3, 9, 7]


def test_low_energy_can_be_heard(app):
    into(app)
    app.game.sides[0].energy = 5
    run_for(app, 1)
    assert heard(app, "heart")


# ---- a player who only listens -------------------------------------------
class Listener:
    """Wrestles by ear alone, and needs over half a second to choose."""
    KEYS = {CONTROL: pygame.K_SPACE, RESIST: pygame.K_x,
            RELEASE: pygame.K_c}

    def __init__(self, app, listens=True):
        self.app, self.listens = app, listens
        self.queue, self.now, self.wait = [], 0.0, 0.0
        self.side = self.above = 0
        self.near, self.ready = False, 0.0
        self.dice = random.Random(1)
        really = app.play

        def listen(group, name, *details, side=0, reach=3, **how):
            late = 0.65 if name == "rival_choice" else 0.3
            self.queue.append((self.now + late, name, details, side))
            really(group, name, *details, side=side, reach=reach, **how)
        app.play = listen

    def notice(self, name, details, side):
        if name == "presence":
            self.above, self.near = details
            self.side = side
        elif name == "rival_reach":
            press(self.app, pygame.K_x)
        elif name == "beat":
            self.near = False
            if not self.listens:
                press(self.app, self.dice.choice(list(self.KEYS.values())))
        elif name == "rival_choice" and self.listens:
            press(self.app, self.KEYS[ANSWER[kind(details[0])]])

    def update(self):
        self.app.update(0.01)
        self.now += 0.01
        while self.queue and self.queue[0][0] <= self.now:
            self.notice(*self.queue.pop(0)[1:])
        self.ready = (self.ready + 0.01
                      if self.app.game.state == READY else 0.0)
        if self.ready > 1:
            press(self.app, pygame.K_SPACE)
        self.wait -= 0.01
        if self.wait > 0:
            return
        self.wait = 0.45
        if self.near:
            press(self.app, pygame.K_SPACE)
            self.near = False
        elif self.side:
            press(self.app, pygame.K_RIGHT if self.side > 0 else
                  pygame.K_LEFT)
            self.side = 0
        elif self.above:
            press(self.app, pygame.K_UP if self.above > 0 else
                  pygame.K_DOWN)
            self.above = 0


def wins_by_ear(tmp_path, level, listens=True):
    won = 0
    for seed in range(8):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start(Rules(level, seed % 4), seed=seed)
        player = Listener(app, listens)
        while app.game.state != OVER:
            player.update()
        won += app.game.winner == 0
    return won


@pytest.mark.parametrize("level, least", [("easy", 7), ("standard", 5)])
def test_whole_matches_can_be_won_by_ear_alone(tmp_path, level, least):
    assert wins_by_ear(tmp_path, level) >= least


def test_listening_makes_the_difference(tmp_path):
    assert wins_by_ear(tmp_path, "standard", False) <= 3


def test_sounds_and_speech_never_change_the_match(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(advanced=True), seed=9)
        for _ in range(1500):
            key = dice.choice((pygame.K_RIGHT, pygame.K_UP, pygame.K_SPACE,
                               pygame.K_x, pygame.K_c, pygame.K_z,
                               pygame.K_l))
            app.key(key)
            run_for(app, 0.05)
            app.key_up(key)
            if app.game.state == OVER:
                break
            log.append(app.board_view())
        logs.append(log)
    assert logs[0] == logs[1] == logs[2] and len(logs[0]) > 100


# ---- speech --------------------------------------------------------------
def test_nothing_is_said_during_a_contest(app):
    into(app)
    count = len(app.spoken)
    while app.game.state == CONTEST:
        app.update(0.01)
        assert app.game.state != CONTEST or len(app.spoken) == count


def win(app, mine=RELEASE, theirs=RESIST):
    app.game.choose(0, mine)
    app.game.choose(1, theirs)
    run_for(app, app.game.left + 0.6)


def test_points_are_told_between_the_phases(app):
    into(app)
    for _ in range(3):
        win(app)
    assert app.spoken[-1] == ("Takedown: 2 points for you. 2 to 0. You have "
                              "control.")
    assert heard(app, "points") == [("arcade", "points", 0, 2)]
    run_for(app, 2)
    for _ in range(4):
        win(app)
    run_for(app, 0.5)
    assert app.spoken[-1] == ("The hold is complete: 3 points for you. 5 to "
                              "0.")


def test_practice_tells_what_would_have_won(app):
    app.start(Rules("easy", 3, drill="contest"), seed=1)
    app.game.rival = Still()
    press(app, pygame.K_SPACE)
    run_for(app, SET_TIME + 0.1)
    win(app, CONTROL, RESIST)
    run_for(app, 0.6)
    assert app.spoken[-1] == "They chose resist. C, release, beats it."
    assert app.score_text() == "You won 0 of 1 beat."


def test_the_lesson_is_a_whole_match_step_by_step(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.actions()[main.LESSON]()
    player, told = Listener(app), set()
    for _ in range(60000):
        player.update()
        told |= {part for part, text in main.LESSON_TEXT.items()
                 if app.spoken and text in app.spoken[-1]}
        if {CONTEST, "top"} <= told:
            break
    assert {CONTEST, "top"} <= told


def finish(app, mine, theirs):
    go(app)
    g = app.game
    g.period, g.clock = g.rules.periods, 0.0
    g.tally[0].points, g.tally[1].points = mine, theirs
    run_for(app, 1.8)
    assert g.state == OVER


def test_the_end_and_the_high_score(app):
    app.start(Rules(), "", "standard", seed=1)
    finish(app, 7, 3)
    assert app.spoken[-1] == (
        "Period 2 is over, 7 to 3. You win the match! A new high "
        "score! Press Enter for the menu.")
    assert app.records == {"standard": 4}
    app.draw()


def test_a_period_and_a_tie(app):
    go(app)
    app.game.clock = 0.0
    run_for(app, 1.5)
    assert app.spoken[-1] == ("Period 1 is over, 0 to 0. Press Space for "
                              "period 2.")
    go(app)
    app.game.clock = 0.0
    run_for(app, 1.5)
    assert "A tie! The next points win." in app.spoken[-1]


def test_a_career_and_two_players(app):
    app.actions()[main.CAREER]()
    for beaten in range(4):
        assert f"match {beaten + 1}." in app.spoken[-1]
        assert app.game.style == STYLES[beaten]
        finish(app, 5, 1)
        press(app, pygame.K_RETURN)
    finish(app, 1, 5)
    assert "Your career ends with 4 wins." in app.spoken[-1]
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"
    app.actions()[main.TWO]()
    seed = app.game.seed
    finish(app, 2, 1)
    press(app, pygame.K_RETURN)
    assert app.game.seed == seed and "Player 2." in app.spoken[-1]
    finish(app, 6, 1)
    assert "Player 2 did better." in app.spoken[-1]


def test_the_custom_match(app):
    app.chosen.update({
        "Difficulty": "challenging", "Opponent": "Mirror Finn",
        "Moves": "advanced", "Periods": "3", "Seconds in a period": "60",
        "A complete hold": "wins the match", "Tied matches": "stay a tie"})
    assert app.custom_rules() == Rules("challenging", 3, True, 3, 60.0,
                                       pin=True, extra=False)


def test_every_kind_of_match_starts_and_draws(app):
    for line in [*main.App.GAMES[main.EXTENDED],
                 *main.App.PAGES[main.DRILLS]]:
        if line in app.actions():
            app.leave_game()
            app.actions()[line]()
            assert app.page == "game", line
            press(app, pygame.K_SPACE)
            for _ in range(10):
                run_for(app, 0.5)
                app.draw()


def test_every_choice_has_its_own_shape(app):
    seen = []
    for choice in (CONTROL, RESIST, RELEASE):
        into(app, 0, advanced=True)
        app.game.choose(1, choice)
        page = pygame.Surface((1200, 900))
        app.panel.draw(page, app.game)
        seen.append([page.get_at((x, y))[:3] for x in range(910, 1010)
                     for y in range(260, 340, 4)])
    assert seen[0] != seen[1] != seen[2] != seen[0]
    app.game.choose(0, STRONG)
    app.draw()
