# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.5.0, 31 December 2026

- Grave, the key above Tab, says the last message again. Backspace still does
  it too.
- Some keys moved, so that your left hand reaches them while your right hand
  is on the arrow keys.
- D tells where your opponent is, in place of L. G tells what is going on and
  what you can do, in place of P.
- The old keys still work.

## 1.4.0, 31 December 2026

- **Game controllers are now off until you turn them on.** If you play with a
  controller, turn on Game controllers in Settings. You need the keyboard for
  that once. While it is off, the game does not look for controllers at all.
- The game can look for a new version and install it. Choose Check for updates
  in the main menu. It looks by itself only if you turn that on in Settings.
- If the game stops with an error or does not answer any more, it writes a
  report. You can read it, save it, email it or delete it. Your name, your
  files and other personal information are not in it, and nothing is sent
  until you send it yourself.
- Inside LED Games, the game follows the Settings of LED Games, until you
  change a line in the game itself.
- A problem with a screen reader or a controller no longer ends the game. A
  controller that nobody used can be taken away without stopping the game, and
  one that vibrates too slowly is left alone.
- The game also starts when Windows lists no screen.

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
