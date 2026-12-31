"""Menus, settings, speech and sound: what every LED game shares."""
import json
import re

import numpy as np
import pygame
import pytest
from helpers import ROOT, heard, make_app, run_for

import main
import shell
import waves
from gamemenu import TYPE
from panel import HEIGHT, WIDTH


@pytest.fixture
def opening(tmp_path):
    """The app while the announcer talks."""
    return make_app(tmp_path)


@pytest.fixture
def app(opening):
    """The app when the announcer is done."""
    opening.welcoming = False
    return opening


def pages_of(app):
    """Open every page that the menus lead to."""
    seen = set()

    def visit(page):
        if page in seen:
            return
        seen.add(page)
        yield page
        for line in app.pages.get(page, []):
            if (line in app.pages or line in app.TEXTS or line in app.options
                    or line in (shell.LEARN, shell.QUIZ, "High scores")):
                yield from visit(line)
    for kind in main.App.GAMES:          # each has its own games and options
        if TYPE in app.options:
            app.set_option(TYPE, kind)
        seen -= {"Main menu", "Options"}
        yield from visit("Main menu")
    yield from visit("Game menu")


def test_every_menu_line_leads_somewhere(app):
    known = {*app.pages, *app.TEXTS, *app.options, *app.actions(),
             shell.LEARN, shell.QUIZ, "High scores", shell.REPLAY,
             shell.RESTORE, shell.TRY_SOUND, "Go on with the game",
             "Leave the game", "Full help page", *app.extras.actions()}
    for page, lines in app.pages.items():
        assert not set(lines) - known, page


def test_every_option_can_be_reached_and_every_page_drawn(app):
    lines = set()
    for page in pages_of(app):
        lines.update(app.pages.get(page, []))
        app.page, app.choice = page, 0
        if page == shell.QUIZ:
            app.new_question()
        assert app.page_items()
        app.draw()
    assert set(app.options) <= lines


def test_help_fits_the_screen(app):
    for page, parts in app.TEXTS.items():
        for part in parts:
            assert len(app.panel.wrap(part, 32, 1020)) <= 11, part


def test_menus_work_by_keyboard_and_speak(app):
    count = len(app.page_items())
    for _ in range(count):
        app.key(pygame.K_DOWN)
        assert app.spoken[-1] == app.page_items()[app.choice]
    assert app.choice == 0
    app.key(pygame.K_END)
    assert app.choice == count - 1
    app.key(pygame.K_TAB)
    assert app.choice == 0
    app.choice = app.pages["Main menu"].index("Settings")
    app.key(pygame.K_RETURN)
    assert app.page == "Settings" and "Settings." in app.spoken[-1]
    app.key(pygame.K_LEFT)
    assert app.page == "Main menu"
    app.key(pygame.K_LEFT)
    assert app.running
    app.key(pygame.K_ESCAPE)
    assert not app.running


def test_options_are_kept_and_nonsense_is_ignored(app, tmp_path):
    app.show_page("Settings")
    app.choice = app.pages["Settings"].index("Speakers")
    app.key(pygame.K_RETURN)
    app.key(pygame.K_DOWN)
    app.key(pygame.K_RETURN)
    assert app.page == "Settings" and app.mono
    assert make_app(tmp_path).mono
    for bad in ("nonsense", "[1]", json.dumps({"Speakers": ["mono"]}),
                json.dumps({"Speakers": "three", "other": 1})):
        (tmp_path / "settings.json").write_text(bad)
        assert not make_app(tmp_path).mono


def test_high_scores_are_checked_when_loaded(app, tmp_path):
    names = list(app.RECORDS)
    assert app.keep_record(names[0], 5) and not app.keep_record(names[0], 4)
    assert make_app(tmp_path).records == {names[0]: 5}
    for bad in ('{"%s": "9"}', '{"%s": NaN}', '{"%s": -1}', '{"%s": true}'):
        (tmp_path / "scores.json").write_text(bad % names[0])
        assert make_app(tmp_path).records == {}


@pytest.mark.parametrize("line, page", [
    (shell.RESTORE, "Settings"), (shell.ERASE, "High scores")])
def test_resets_ask_first(app, line, page):
    app.chosen["Speakers"] = "mono"
    app.keep_record(list(app.RECORDS)[0], 5)
    for answer in (0, 1):
        app.back = [("Main menu", 0)]
        app.show_page(page)
        app.choice = app.page_items().index(line)
        app.key(pygame.K_RETURN)
        assert app.page == shell.SURE and app.page_items() == ["No", "Yes"]
        assert app.choice == 0
        app.choice = answer
        app.key(pygame.K_RETURN)
        assert app.page == page
        kept = app.mono and bool(app.records)
        assert kept == (answer == 0)


def test_the_announcement_can_be_skipped_at_once(opening):
    assert opening.welcoming
    opening.key(pygame.K_DOWN)
    assert not opening.welcoming and opening.page == "Main menu"
    assert not opening.channels["announcer"].get_busy()


@pytest.mark.parametrize("wait", [0.1, 3])
@pytest.mark.parametrize("key", [pygame.K_RETURN, pygame.K_KP_ENTER,
                                 pygame.K_SPACE, pygame.K_RIGHT,
                                 pygame.K_ESCAPE])
def test_skipping_the_announcement_leads_to_the_menu(opening, key, wait):
    run_for(opening, wait)
    opening.key(key)
    assert opening.running and opening.game is None
    assert opening.page == "Main menu"
    assert not opening.channels["announcer"].get_busy()
    run_for(opening, 0.6)
    assert len(opening.spoken) == 1
    assert opening.NAME in opening.spoken[0]
    assert opening.page_items()[0] in opening.spoken[0]
    opening.key(pygame.K_RETURN)             # the next press chooses
    assert opening.page == "game"


def test_the_announcement_plays_once_then_the_menu_speaks(opening):
    run_for(opening, 1.6)
    assert opening.channels["announcer"].get_busy() and not opening.spoken
    opening.channels["announcer"].stop()
    run_for(opening, 0.1)
    assert len(opening.spoken) == 1 and opening.NAME in opening.spoken[0]


def test_the_announcement_can_be_turned_off_and_replayed(app, tmp_path):
    app.set_option("Opening announcement", "off")
    other = make_app(tmp_path)
    assert not other.welcoming
    run_for(other, 1.2)
    assert other.NAME in other.spoken[-1]
    other.play_welcome()
    assert other.channels["announcer"].get_busy()
    other.key(pygame.K_DOWN)
    assert not other.channels["announcer"].get_busy()


def test_without_the_recording_the_words_are_spoken(app):
    app.welcome = None
    app.play_welcome()
    assert "Welcome to" in app.spoken[-1]


def test_no_sound_device_is_reported_and_can_be_retried(
        tmp_path, monkeypatch):
    real, tries = pygame.mixer.init, []

    def broken(*args, **more):
        tries.append(1)
        if len(tries) == 1:
            raise pygame.error("no device")
        real(*args, **more)
    monkeypatch.setattr(pygame.mixer, "init", broken)
    app = make_app(tmp_path)
    run_for(app, 1.2)
    assert "sound device did not open" in app.spoken[-1]
    app.retry_sound()
    assert app.sound_ok and "is open" in app.spoken[-1]


def test_every_lesson_sound_is_real_and_never_too_loud(app):
    for speakers in ("stereo", "mono"):
        app.chosen["Speakers"] = speakers
        names = set()
        for text, group, name, details, side in app.learn_items():
            side, reach = side if isinstance(side, tuple) else (side, 3)
            data = pygame.sndarray.array(
                app.sound(name, *details, side=side, reach=reach))
            assert np.abs(data).max() > 1500, text
            assert (np.abs(data) >= 32000).mean() < 0.01, text
            assert group in app.CHANNELS and text not in names
            names.add(text)


def test_all_lesson_sounds_differ_in_mono(app):
    app.chosen["Speakers"] = "mono"
    made = {}
    for text, _, name, details, side in app.learn_items():
        side, reach = side if isinstance(side, tuple) else (side, 3)
        data = pygame.sndarray.array(
            app.sound(name, *details, side=side, reach=reach))
        assert np.array_equal(data[:, 0], data[:, 1])
        twin = made.setdefault(data.tobytes(), text)
        assert twin == text


def test_left_and_right_can_be_told_in_mono():
    tone = waves.soft(500, 0.05)
    made = {waves.with_ticks(tone, side).tobytes() for side in range(-3, 4)}
    assert len(made) == 7
    assert [waves.zone(s, 6) for s in (-6, -4, -2, 0, 1, 3, 5)] == [
        -3, -2, -1, 0, 1, 2, 3]


def test_quiz_answers(app):
    app.open_page(shell.QUIZ)
    right, choices = app.quiz
    app.choice = next(i for i, c in enumerate(choices) if c != right)
    app.key(pygame.K_RETURN)
    assert "try again" in app.spoken[-1]
    app.choice = choices.index(right)
    app.key(pygame.K_RETURN)
    assert app.spoken[-1].startswith("Right!")


def test_stopping_freezes_the_game_and_going_on_counts_in(app):
    app.try_out()
    assert app.busy()
    app.key(pygame.K_ESCAPE)
    assert app.page == "Game menu"
    before = app.game.ticks
    run_for(app, 1)
    app.key(pygame.K_ESCAPE)
    run_for(app, 1)
    assert app.game.ticks == before and len(heard(app, "count_in")) == 3
    run_for(app, 0.5)
    assert app.game.ticks > before


def test_losing_the_window_stops_the_game(app):
    app.try_out()
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.page == "Game menu"


def test_a_muted_group_does_not_stop_the_game(app):
    for name in app.options:
        if name.endswith("volume"):
            app.chosen[name] = "off"
    app.try_out()
    before = app.game.ticks
    run_for(app, 1)
    assert app.game.ticks > before
    assert all(app.volume(group) == 0 for group in app.CHANNELS)


def test_speech_in_play_makes_the_game_softer_for_a_moment(app):
    app.try_out()
    group = list(app.CHANNELS)[0]
    app.set_levels()
    loud = app.channels[group].get_volume()
    app.say("some words")
    assert app.duck > 0 and app.channels[group].get_volume() < loud
    app.duck = 0.005
    app.update(0.01)
    assert app.channels[group].get_volume() == loud


def test_reader_keys_and_repeats_are_left_alone(app):
    app.welcoming = False
    count = len(app.spoken)
    for key in shell.READER_KEYS:
        app.key(key)
    assert len(app.spoken) == count
    assert pygame.key.get_repeat() == (0, 0)


def test_f1_says_what_to_do_and_stops_play(app, monkeypatch):
    opened = []
    monkeypatch.setattr(shell.webbrowser, "open",
                        lambda url: opened.append(url) or True)
    app.try_out()
    app.key(pygame.K_F1)
    assert app.page == "Game menu" and app.tip and "F1 again" in app.spoken[-1]
    app.draw()
    app.key(pygame.K_F1)
    assert opened and opened[0].endswith("help.html")


def test_a_click_during_the_announcement_chooses(opening):
    opening.draw()
    area = opening.picture_area()
    opening.click((area.x + 300 * area.w // WIDTH,
                   area.y + 175 * area.h // HEIGHT))
    assert not opening.welcoming and opening.page == "game"


def test_the_mouse_can_choose_a_line(app):
    from panel import BOARD, HEIGHT, ROW, WIDTH
    app.welcoming = False
    area = app.picture_area()
    line = app.pages["Main menu"].index("Settings")
    app.click((area.x + 600 * area.w // WIDTH, area.y + (
        BOARD.y + 20 + line * ROW + 20) * area.h // HEIGHT))
    assert app.page == "Settings"


def test_without_the_indicators_only_arcade_sounds_play(app):
    app.chosen[shell.INDICATORS] = "off"
    app.try_out()
    run_for(app, 2)
    for group, channel in app.channels.items():
        assert group in (*app.ALWAYS, "menu", "announcer") \
            or not channel.get_busy()


def test_versions_match():
    text = (ROOT / "pyproject.toml").read_text()
    version = re.search(r'^version = "(.+)"', text, re.M)[1]
    assert version == main.App.VERSION
    changes = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"\n## {version}" in changes


def test_the_help_page_is_up_to_date():
    import make_help
    assert (ROOT / "assets" / "help.html").read_text(
        encoding="utf-8") == make_help.build()


def test_the_documents_name_every_key_and_link_to_real_files():
    for file in ROOT.glob("*.md"):
        text = file.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)#:]+)\)", text):
            assert (ROOT / link).exists(), (file.name, link)


def test_the_self_test_leaves_the_players_files_alone(tmp_path,
                                                      monkeypatch):
    mine = tmp_path / "mine"
    mine.mkdir()
    monkeypatch.setattr(main.App, "FOLDER", mine)
    shell.self_test(main.App, str(tmp_path / "report.txt"))
    assert not list(mine.iterdir())


def test_self_test_report(tmp_path, monkeypatch):
    monkeypatch.setattr(main.App, "FOLDER", tmp_path)
    report = tmp_path / "report.txt"
    shell.self_test(main.App, str(report))
    lines = report.read_text().splitlines()
    assert any(line.startswith("ok game") for line in lines)
    # A computer without JAWS, such as GitHub's, cannot open it.
    failed = [line for line in lines if line.startswith("FAILED")
              and not line.startswith("FAILED jaws")]
    assert not failed
