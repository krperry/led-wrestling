# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.3.0, 30 December 2026

- Works with a game controller, in the menus and in the games. The part Game
  controller in the help tells what each button does, and so does Controller
  buttons in the Help menu. The keyboard works as before.
- The controller vibrates with what happens in a game. Controller vibration,
  in Settings, turns that off.

## 1.2.0, 29 December 2026

- Settings has a new line, Game sounds. Three kinds of sound can now each be
  on or off: the opening announcement, the sounds for blind players, and the
  game sounds. Turning one off never changes the other two.
- The opening announcement fits everybody. It no longer talks about listening.

## 1.1.0, 25 December 2026

- The menu is simpler. Play starts the chosen game at once. The line Game
  after it chooses another one.
- The choices of the custom game and the practice are in Options now, and the
  sound lessons and the sound quiz are in Help.

## 1.0.0, 25 December 2026

The first version. The automatic tests pass, but blind players have not tested
it yet, and their reports are very welcome.

- Matches against four opponents at three levels, a career, and matches for
  two who take turns
- Walking, reaching and standing firm
- A contest in beats with three choices that beat each other in a circle
- Holds, escapes and turning a hold round
- Advanced moves: strong control and a bonus zone
- A lesson that stops before each new part
- A scripted player can win by ear alone
- Speech through JAWS, NVDA, other screen readers or Windows
- Stereo, or mono with ticks to count
- Practice, sound lessons and a sound quiz
- An opening announcement and the script that makes it
- A Windows installer
- Open source under the MIT License
