# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `game.py` | rules, times, chances | `engine.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | this game's field | `game.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same, apart from
small fixes, in LED Basketball, LED Sub Chase, LED Tank Battle, LED Bowling,
LED Auto Race, LED Golf, LED Word Arcade, LED Codebreaker, LED Gravity, LED
Space Defense, LED Ski Slalom, LED Soccer and LED Hockey, and in the fighting
games LED Boxing, LED Karate, LED Fencing, LED Wrestling and LED Street
Fighting. Each game has its own copy, so each stands alone.

## The game's state

    ready -> set -> neutral -> shift -> contest -> shift -> hold
               ^                          |         ^        |
               |                          v         |        v
               +---------- show <---------+---------+--- turned round

- `ready` waits for the player.
- `neutral` is walking and reaching.
- `shift` is the pause before someone's first beat in a new part. No choice
  counts there, so a key pressed too long does nothing.
- `contest` and `hold` run in beats, with a short gap for the result.
- `show` tells a result. Then both are back at their places.

## One rule for everything

`settle(a, b)` is the whole contest: two choices in, a winner, nobody or
"apart" out. It is the same in the contest and in the hold, and the same for
both sides. The keys for the choices never change, so there is no second set
of keys to learn.

## One step of time

1. In `neutral`, you walk, then the computer decides, then all timers move on
   for both. Reaches that end in the same step are settled together, and count
   as even.
2. In a beat, the computer may choose or change. The beat ends, and only then
   are both choices compared. So it never matters who was first.
3. The clock moves. A period waits for the end of a beat or a reach.

## The computer

`Rival` uses only the same calls as a player. For each beat it picks a moment
for its choice, a reaction time, and sometimes a moment for a bluff. It reads
your choice only after that reaction time, which is also how long it takes to
answer you. If you have not chosen yet, it knows nothing about you.

The first version of the computer chose once and never changed. Then a player
who waited and answered won every beat, on every level. With one change for
each side, answering too early has a price, and so has answering too late. A
scripted player that presses at random loses most matches, and one that
listens wins most of them.

## Three meters

The plan for the game asks for energy, control and balance. Energy is a number
from 0 to 100. Balance is the three steps of the contest. Control is the hold
with its 4 beats and its grip of 3.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.
