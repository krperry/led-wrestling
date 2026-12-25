# Testing

## Automatic tests

    uv run pytest

- `tests/test_game.py`: the rules, with no clock or device
- `tests/test_app.py`: this game's keys, sounds and words, and a player who
  uses only the sounds
- `tests/test_shell.py`: menus, settings, speech, stopping, high scores and
  missing sound devices

They use dummy sound and video devices, and also run on GitHub for every push.
The build script starts the compiled game with `--self-test`, which checks its
files, its sound device and its speech libraries.

## What the tests of this game cover

- Every pair of choices, and that the order of choosing never matters
- Walking, reaching side by side only, stepping away, standing firm, and two
  reaches at once
- The length of beats, one change for each side, and what everything costs
- That rest always brings enough energy for the next choice
- Takedowns, complete holds, broken holds, escapes and turned holds
- Leaving the mat, contests and holds without a winner
- Strong control and the bonus zone
- Periods, ties, and beats that are finished after the clock
- That keys of another part of the match do nothing, and answer with a sound
- That a key held from the reach into the contest does not choose
- That opponents keep the rules and answer only after their reaction time
- That the same presses and the same seed give the same match at different
  frame rates
- That a choice is heard only once it has been made, and that all choices
  differ in mono
- That sounds and speech never change a match
- The step-by-step lesson, played by ear
- A scripted player who hears only the sounds and needs 0.65 seconds for each
  choice. It wins most easy and standard matches. One that presses at random
  loses most of them.

That scripted player knows the sounds perfectly. It shows that the information
is there, and not that a person finds it easy.

## Tests that need a person

None of these had been done when version 1.0.0 was released.

- [ ] JAWS: every menu, a whole game, every question key
- [ ] NVDA: the same
- [ ] Windows speech with no screen reader running: the same
- [ ] Learn the sounds from scratch with ACCESSIBILITY.md, never having played
- [ ] A whole game in stereo with headphones
- [ ] A whole game in mono with one ear
- [ ] A whole game by keyboard with the screen off
- [ ] A blind and a sighted player taking turns or comparing scores
- [ ] Whether any sound is unpleasant, too loud or hides another
- [ ] Wireless headphones
- [ ] Install, play and uninstall on a clean computer
- [ ] High contrast and full screen, by a player with low vision

## Known limits

- The delay from a key press to the sound was not measured. The mixer's buffer
  is about 6 thousandths of a second, and the sound card adds more.
- The installer is not signed.
- Linux and macOS have not been tried.
