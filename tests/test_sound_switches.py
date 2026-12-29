"""The three kinds of sound are each on or off without changing the others."""
from itertools import product

import pytest

from helpers import make_app
import gamemenu
import main
import shell

OPENING = "Opening announcement"


@pytest.mark.parametrize("kind", list(main.App.GAMES))
@pytest.mark.parametrize("blind, game, opening",
                         list(product(shell.ON_OFF, repeat=3)))
def test_each_switch_works_alone(tmp_path, kind, blind, game, opening):
    app = make_app(tmp_path)
    for name, value in ((shell.INDICATORS, blind), (shell.GAME_SOUNDS, game),
                        (OPENING, opening)):
        app.set_option(name, value)
    app = make_app(tmp_path)             # the choices were saved
    assert app.welcoming == (opening == "on")
    app.update(1.6)
    assert app.channels["announcer"].get_busy() == (opening == "on")
    app.stop_welcome()

    app.chosen[gamemenu.TYPE] = kind
    tried = set()
    for _, group, name, details, side in app.learn_items():
        app.stop_sounds()
        side, reach = side if isinstance(side, tuple) else (side, 3)
        app.play(group, name, *details, side=side, reach=reach)
        ours = group in app.ALWAYS
        assert app.channels[group].get_busy() == (
            (game if ours else blind) == "on"), (group, name)
        tried.add(ours)
    assert tried == {False, True}


def test_every_game_sound_has_a_channel(tmp_path):
    app = make_app(tmp_path)
    assert set(app.ALWAYS) <= set(app.CHANNELS)
    assert set(app.CHANNELS) - set(app.ALWAYS)


def test_the_switches_are_in_settings(tmp_path):
    lines = make_app(tmp_path).pages["Settings"]
    assert {shell.INDICATORS, shell.GAME_SOUNDS, OPENING} <= set(lines)
