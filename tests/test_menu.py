"""The main menu: Play, the type of game, the game, and its options."""
import pygame
import pytest
from helpers import ROOT, make_app

import main
from gamemenu import (DRILLS, ORIGINAL, THE_ORIGINAL, TYPE, choices,
                      game_line)

GAMES = main.App.GAMES
LAST = ["Options", "High scores", "Settings", "Help",
        "Check for updates"]
ALL = [(kind, name) for kind, names in GAMES.items() for name in names]


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    return app


def choose(app, *lines):
    """Go to each line with Down Arrow, and press Enter."""
    for line in lines:
        items = [item.lower() for item in app.page_items()]
        for _ in items:
            now = items[app.choice]
            if now.split(", selected")[0].split(": ")[0] == line.lower():
                break
            app.key(pygame.K_DOWN)
        else:
            pytest.fail(f"{line} is not in {items}")
        app.key(pygame.K_RETURN)


def lines_of(kind):
    options = choices(GAMES)
    return ["Play", *(line for line in (TYPE, game_line(kind, GAMES))
                      if line in options), *LAST]


@pytest.mark.parametrize("kind, name", ALL)
def test_play_starts_the_chosen_game(app, monkeypatch, kind, name):
    started = []
    really = app.actions

    def actions():
        found = really()
        return {**found, name: lambda: (started.append(name), found[name]())}
    monkeypatch.setattr(app, "actions", actions)
    if len(GAMES) > 1:
        choose(app, TYPE, kind)
        assert app.page == "Main menu"
        assert app.spoken[-1] == f"Main menu. {TYPE}: {kind}"
    assert app.pages["Main menu"] == lines_of(kind)
    line = game_line(kind, GAMES)
    if len(GAMES[kind]) > 1:
        assert app.options[line][0] == GAMES[kind]
        choose(app, line, name)
        assert app.spoken[-1] == f"Main menu. {line}: {name}"
    else:
        assert line not in app.options
    app.key(pygame.K_HOME)
    app.key(pygame.K_RETURN)
    assert started == [name] and app.page == "game"
    assert bool(getattr(app, "original", None)) == (kind == ORIGINAL)


@pytest.mark.parametrize("kind", GAMES)
def test_options_are_those_of_the_type(app, kind):
    if len(GAMES) > 1:
        app.set_option(TYPE, kind)
    choose(app, "Options")
    assert app.page == "Options"
    lines = app.pages["Options"]
    assert lines == main.App.GAME_OPTIONS[kind]
    assert (DRILLS in lines) == (kind != ORIGINAL)
    for line in lines:
        assert line in app.options or line in app.pages, line


def test_the_choice_is_remembered(app, tmp_path):
    kind = list(GAMES)[-1]
    if len(GAMES) > 1:
        app.set_option(TYPE, kind)
    app.set_option(game_line(kind, GAMES), GAMES[kind][-1])
    again = make_app(tmp_path)
    assert again.page_items() == app.page_items()
    assert GAMES[kind][-1] in " ".join(again.page_items())


def test_restoring_the_defaults_restores_the_menu(app):
    kind = list(GAMES)[-1]
    if len(GAMES) > 1:
        app.set_option(TYPE, kind)
    choose(app, "Settings", main.shell.RESTORE, "Yes")
    first = next(iter(GAMES))
    assert app.game_type == first
    assert app.pages["Main menu"] == lines_of(first)
    assert app.pages["Options"] == main.App.GAME_OPTIONS[first]
    app.key(pygame.K_ESCAPE)             # back to the line that led here
    assert app.spoken[-1] == "Main menu. Settings"


def test_the_readme_names_all_that_the_menus_offer():
    text = " ".join((ROOT / "README.md").read_text(encoding="utf-8")
                    .replace("**", "").split()).lower()
    names = [name for _, name in ALL if name != THE_ORIGINAL]
    names += [line for lines in main.App.GAME_OPTIONS.values()
              for line in lines]
    names += main.App.PAGES[DRILLS]
    assert not [name for name in names if name.lower() not in text]
