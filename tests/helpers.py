"""Shared by the tests: no window, no sound device, no speech."""
import os
import random
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import main                                                    # noqa: E402


def make_app(folder: Path, seed: int = 3, **more):
    """The app with fake speech, and a list of what it says and plays."""
    class Quiet(main.App):
        FOLDER = folder
    spoken: list[str] = []
    app = Quiet(speak=lambda text, interrupt=True: spoken.append(text),
                rng=random.Random(seed), **more)
    app.spoken, app.deaf, app.played = spoken, 0, []
    really_play = app.play

    def play(group, name, *details, **how):
        app.played.append((group, name, *details))
        really_play(group, name, *details, **how)
    app.play = play
    return app


def run_for(app, seconds: float, step: float = 0.01) -> None:
    for _ in range(round(seconds / step)):
        app.update(step)


def heard(app, name: str) -> list[tuple]:
    return [played for played in app.played if played[1] == name]
