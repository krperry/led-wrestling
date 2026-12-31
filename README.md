# LED Wrestling

A wrestling match on a mat of lights, in the style of old LED handhelds. Walk
up to your opponent, reach for them, and then contest in slow beats: control,
resist or release. Each one beats one of the others. You hear what your
opponent chooses, and answer before the beat ends. You can play it entirely by
ear. Sighted players get a mat made of lights. Both play the same game by the
same rules. It is an abstract arcade game, and it does not show or teach real
wrestling.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-wrestling/releases/latest) and run it.
You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

1. Press the Space bar to start. Two low notes say get ready, and a bell says
   go.
2. Walk with the arrow keys toward the shuffling. When it has a double bell in
   it, press the Space bar to reach.
3. Now the contest begins. A wooden block starts each beat. Listen to what
   your opponent chooses, and answer.
4. A push up is control: press X. Three hard knocks are resist: press C. A
   whistle that falls is release: press the Space bar.
5. Win until you hear three bells. Then you have control, and score 2 points.
   Win 4 beats more, and the hold is complete.

## Keys

| Key | On your feet | In a contest or a hold |
|---|---|---|
| Arrows | Walk. Hold one to keep going. | Nothing: a short sound says so |
| Space bar | Reach, when you are side by side | Control |
| X | Stand firm | Resist |
| C | Nothing: a short sound says so | Release, or slip out |
| Z | Nothing: a short sound says so | Strong control, with the advanced moves |

These work at any time, and never change the match:

| Key | What it tells |
|---|---|
| S | Score and period |
| D | Where your opponent is, and whether you can reach them |
| E | Energy, and the balance, or the hold and the grip |
| G | What is going on, what was chosen, and which keys do something now |
| T | Time left |
| K | Numbers of this match |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the match and open the game menu |

## Rules

- The mat has 7 columns and 7 rows. There are two periods of 90 seconds, and
  the points add up.
- After a tie, the next points win.
- A beat or a reach that has begun may still be finished at zero.

### On your feet

- A step takes 0.26 seconds.
- You can reach when you are side by side, or one above the other. A reach
  takes 0.4 seconds, and longer on each level: 2.2 times on easy, 1.7 times on
  standard and 1.4 times on challenging. The same goes for your opponent.
- If the other side steps away before it ends, the reach finds nobody, and
  costs 0.6 seconds of balance.
- If it finds them, the contest begins, with one step of balance for the side
  that reached.
- X stands firm for 0.9 seconds. If a reach meets that, the side that stood
  firm starts with the better balance.
- If both reach at once, the contest starts even.

### The three choices

**Control beats release. Release beats resist. Resist beats control.**

- In each beat, both choose once, and may change once. A choice can be heard
  and seen at once.
- Doing nothing loses to control only, and gives you a rest.
- If one side releases while the other releases too, or does nothing, both
  come apart.
- What counts is what both have chosen when the beat ends. It does not matter
  who was first.

| Level | A beat lasts | Your opponent can answer after about | How often they do |
|---|---|---|---|
| Easy | 2.8 seconds | 0.9 seconds | 35 of 100 times |
| Standard | 2.1 seconds | 0.65 seconds | 45 of 100 times |
| Challenging | 1.6 seconds | 0.42 seconds | 85 of 100 times |

Sometimes your opponent also changes without being asked. That is a bluff, and
it is more common on the harder levels.

### The contest

- Whoever wins a beat gets one step of balance. At three steps, they take the
  other side down: 2 points, and they have control.
- A beat won with control also moves both one square. If that leaves the mat,
  both go back to their places.
- After 8 beats without a takedown, both go back too.

### The hold

One side has control, the other side is held. The three choices work as
before.

- **The side with control** must win 4 beats to complete the hold. That is 3
  points. In a custom match, it can end the match instead.
- **The side that is held** must win 3 beats to get out. Each one also starts
  the hold again from nothing. If the last one is won with release, it is an
  escape: 1 point, and both go back to their places. If it is won with control
  or resist, the hold is turned round: 2 points, and now they have control.
- If the side that is held releases, and the other side releases too or does
  nothing, that is an escape as well.
- After 12 beats, both go back to their places.

### Energy

| What | Costs |
|---|---|
| Control | 12 |
| Release | 8 |
| Resist | 6 |
| Strong control | 20 |
| A reach | 6 |
| Standing firm | 4 |

You have at most 100. Each beat gives back 3, and a beat without a choice 12
more. On your feet, you get 9 a second. So you can never be stuck: one beat of
rest is enough for the next choice. A change costs as much as a new choice.

### Advanced moves

- **Strong control** is Z. It counts double, but you must do without it in the
  next beat. If it loses while you have control, your grip loses two instead
  of one.
- **The bonus zone** is the middle nine squares. A takedown that starts there
  scores 1 point more. Your steps have a small bell in them there.
- Your opponent uses both too.

### The opponents

- **Granite Joe** stands firm and resists.
- **Tumble Reed** slips away whenever they can.
- **Big Lantern** always goes for control.
- **Mirror Finn** does a bit of everything.

They follow the same rules, pay the same energy, and react only to what can be
seen and heard. They do not know which key you will press.

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game** chooses which one that is.
3. **Options** has the choices of the custom match and the practice.
4. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Kinds of matches

- **Wrestle the computer:** Granite Joe, standard level.
- **Easy match:** the same opponent, with longer beats.
- **Challenging match:** Mirror Finn, with the advanced moves.
- **Career:** one opponent after the other, until you lose. It gets harder.
- **Two players, one after the other:** both meet the same opponent. The
  better result wins.
- **Custom match:** difficulty, opponent, moves, periods, their length, what a
  complete hold does, and ties.
- **Practice**, in Options: a lesson step by step, moving around, reaching,
  the contest, on top, held, and sparring. There are no clocks.

## Options

The Custom match and the match for two players use these. Practice uses the
Difficulty and the Moves. The other matches have settings of their own.

- **Difficulty:** easy; standard; challenging. At first easy.
- **Opponent:** Granite Joe; Tumble Reed; Big Lantern; Mirror Finn. At first
  Granite Joe.
- **Moves:** simple; advanced. At first simple.
- **Periods:** 1, 2 or 3. At first 2.
- **Seconds in a period:** 60, 90 or 120. At first 90.
- **A complete hold:** 3 points; wins the match. At first 3 points.
- **Tied matches:** next points win; stay a tie. At first next points win.
- **Practice:** Lesson, step by step; Moving around; Reaching; The contest; On
  top; Held; Sparring; Practice guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### In the game

| Control | What it does |
| --- | --- |
| Directional pad or left stick | On your feet: walk. Hold one to keep going. In a contest or a hold: nothing: a short sound says so. |
| A | On your feet: reach, when you are side by side. In a contest or a hold: control. |
| B | On your feet: stand firm. In a contest or a hold: resist. |
| X | On your feet: nothing: a short sound says so. In a contest or a hold: strong control, with the advanced moves. |
| Y | On your feet: nothing: a short sound says so. In a contest or a hold: release, or slip out. |
| Left bumper | Where your opponent is, and whether you can reach them. |
| Right bumper | Score and period. |
| Left trigger | Energy, and the balance, or the hold and the grip. |
| Right trigger | What is going on, what was chosen, and which keys do something now. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Time left; Numbers of this match. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Wrestling`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono replaces left and right with ticks that you
  can count.
- Pulse of the opponent: on or off. When off, you hear only their steps,
  reaches and choices.
- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDWrestlingSetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `game.py`: the rules, with no sound, picture or keys

- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Wrestling is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a new game in the style of old LED handhelds. It is not connected with
Mattel or any other maker, and contains no part of their programs, manuals or
artwork.
