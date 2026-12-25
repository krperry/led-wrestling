"""The sounds of LED Wrestling, all made from arithmetic.

A higher note means higher up in the picture. The three choices of the rival
have three clearly different sounds: control pushes up, resist knocks hard
and level, and release slips down.
"""
import numpy as np

from waves import (RATE, bell, envelope, fall_off, join, mix, noise, pulse,
                   silence, slide, soft)

ROW_NOTES = (262, 311, 370, 440, 523, 622, 740)


# ---- on the mat ----------------------------------------------------------
def step(row: int, bonus: bool = False) -> np.ndarray:
    """Your foot on the mat, with the note of the row."""
    foot = mix(fall_off(noise(0.05, 0.35, 0.004, 14)),
               soft(ROW_NOTES[row] / 2, 0.06, 0.55))
    return join(foot, bell(1760, 0.04, 0.4)) if bonus else foot


def tone(above: int) -> float:
    return 330 * 2 ** (above / 7)


def presence(above: int, near: bool = False) -> np.ndarray:
    """The rival shuffles. The note bends up if they are higher up than you,
    and down if lower down. Beside you, there is a double bell."""
    note = tone(above)
    bend = 1.35 if above > 0 else 0.74 if above < 0 else 1.0
    body = mix(pulse(note, 0.05, 0.3, 0.4),
               slide(note, note * bend, 0.1, 0.6))
    if not near:
        return body
    ping = bell(note * 4, 0.045, 0.7)
    return join(body, ping, ping)


def rival_step(above: int, closer: int = 0) -> np.ndarray:
    """The rival's foot: up if they come closer, down if they go."""
    note = tone(above) / 2
    foot = mix(fall_off(noise(0.04, 0.4, 0.003, 18)), soft(note, 0.05, 0.6))
    if not closer:
        return foot
    return join(foot, silence(0.02),
                soft(note * (1.5 if closer > 0 else 0.67), 0.05, 0.6))


def edge() -> np.ndarray:
    return mix(fall_off(noise(0.08, 0.5, 0.002, 20)), soft(85, 0.1, 0.8))


def bump() -> np.ndarray:
    return join(soft(110, 0.05, 0.8), soft(140, 0.06, 0.8))


def my_reach() -> np.ndarray:
    return join(soft(220, 0.05, 0.5), soft(330, 0.06, 0.5))


def rival_reach(seconds: float) -> np.ndarray:
    """The rival reaches for you. It ends when the reach does."""
    count = int(RATE * seconds)
    t = np.arange(count) / RATE
    wave = slide(300, 1000, seconds, 0.8)[:count]
    wave = np.pad(wave, (0, count - len(wave)))
    return wave * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t))


def my_brace() -> np.ndarray:
    return join(soft(196, 0.04, 0.6), soft(196, 0.06, 0.6))


def rival_brace() -> np.ndarray:
    part = pulse(420, 0.03, 0.55, 0.15)
    return join(part, silence(0.03), part)


def my_miss() -> np.ndarray:
    return noise(0.14, 0.45, 0.05, 6)


def rival_miss() -> np.ndarray:
    return mix(noise(0.12, 0.3, 0.04, 2), slide(900, 500, 0.12, 0.3))


def locked() -> np.ndarray:
    return pulse(130, 0.03, 0.4, 0.5)


def tired() -> np.ndarray:
    return join(pulse(150, 0.06, 0.45, 0.5), silence(0.03),
                pulse(110, 0.1, 0.45, 0.5))


def heart() -> np.ndarray:
    return join(soft(62, 0.07, 0.95), silence(0.07), soft(55, 0.09, 0.8))


# ---- the contest ---------------------------------------------------------
def contest(better: int | None) -> np.ndarray:
    """It begins: two thuds, and then who has the better start."""
    thud = mix(fall_off(noise(0.08, 0.7, 0.001, 20)), soft(98, 0.1, 0.9))
    after = {None: bell(660, 0.2, 0.7),
             0: join(bell(660, 0.08, 0.8), bell(990, 0.2, 0.8)),
             1: join(pulse(330, 0.08, 0.5, 0.4), pulse(220, 0.2, 0.5, 0.4))}
    return join(thud, silence(0.05), thud, after[better])


def beat(upper: int | None) -> np.ndarray:
    """A new beat: choose now. It also tells who has control."""
    if upper is None:                        # nobody: one wooden block
        return mix(fall_off(noise(0.02, 0.6, 0.001, 3)), soft(520, 0.05,
                                                              0.8))
    if upper == 0:                           # you: two high ones
        block = mix(fall_off(noise(0.02, 0.5, 0.001, 1)), soft(1040, 0.05,
                                                               0.7))
        return join(block, silence(0.04), block)
    return mix(pulse(82, 0.24, 0.6, 0.3),    # the rival: one low growl
               pulse(87, 0.24, 0.3, 0.3))


def hurry() -> np.ndarray:
    """The last part of a beat."""
    return pulse(1900, 0.02, 0.4, 0.1)


def rival_choice(choice: str) -> np.ndarray:
    """What the rival has chosen in this beat."""
    if choice in ("control", "strong"):      # a push upward
        push = mix(slide(180, 520, 0.24, 0.7), pulse(90, 0.24, 0.35, 0.4))
        return join(push, push) if choice == "strong" else push
    if choice == "resist":                   # three hard, level knocks
        knock = mix(pulse(620, 0.035, 0.6, 0.15),
                    fall_off(noise(0.035, 0.4, 0.001, 2)))
        return join(knock, silence(0.04), knock, silence(0.04), knock)
    count = int(RATE * 0.3)                  # a whistle that slips down
    pitch = np.geomspace(2000, 700, count)
    wave = np.sin(2 * np.pi * np.cumsum(pitch) / RATE)
    return wave * envelope(count, 0.02) * 0.6


def my_choice(choice: str) -> np.ndarray:
    """The same three, short and soft."""
    if choice in ("control", "strong"):
        push = slide(200, 330, 0.08, 0.5)
        return join(push, push) if choice == "strong" else push
    if choice == "resist":
        knock = soft(300, 0.03, 0.5)
        return join(knock, silence(0.02), knock)
    return slide(500, 300, 0.09, 0.5)


def swing(balance: int, won: int) -> np.ndarray:
    """A beat was won. Then the balance: bells for you, buzzes for them."""
    result = (bell(1175, 0.1, 0.8) if won == 0 else
              pulse(196, 0.12, 0.5, 0.4))
    if balance == 0:
        return join(result, silence(0.03), soft(440, 0.1, 0.5))
    pip = (bell(784, 0.07, 0.8) if balance > 0 else
           pulse(147, 0.07, 0.5, 0.4))
    return join(result, silence(0.03),
                *(join(pip, silence(0.025)) for _ in range(abs(balance))))


def even() -> np.ndarray:
    """Nobody won the beat."""
    return join(soft(440, 0.04, 0.5), silence(0.03), soft(440, 0.04, 0.5))


def pushed(won: int) -> np.ndarray:
    """Both move one square."""
    return noise(0.12, 0.3, 0.03, 12)


# ---- the hold ------------------------------------------------------------
def shift(upper: int) -> np.ndarray:
    """Someone has control now: up for you, down for the rival."""
    notes = (330, 440, 554, 659) if upper == 0 else (330, 262, 208, 165)
    return join(*(mix(soft(n, 0.1, 0.6), pulse(n, 0.1, 0.25, 0.3))
                  for n in notes))


def hold(who: int, count: int) -> np.ndarray:
    """The hold goes on: one note more for each beat of it."""
    if who == 0:
        notes = [bell(523 * 2 ** (n * 3 / 12), 0.08, 0.8)
                 for n in range(count)]
    else:
        notes = [pulse(262 * 2 ** (n * 3 / 12), 0.08, 0.5, 0.45)
                 for n in range(count)]
    return join(*(join(note, silence(0.02)) for note in notes))


def grip(upper: int, left: int) -> np.ndarray:
    """The hold gets looser: a creak, and what is left of it."""
    creak = pulse(110 if upper == 0 else 160, 0.16, 0.5, 0.12, 0.02)
    creak = creak * (0.6 + 0.4 * np.sign(np.sin(
        2 * np.pi * 24 * np.arange(len(creak)) / RATE)))
    note = (pulse(233, 0.05, 0.5, 0.4) if upper == 0 else
            bell(988, 0.05, 0.8))
    return join(creak, silence(0.03),
                *(join(note, silence(0.03)) for _ in range(left)))


def escape(who: int) -> np.ndarray:
    """The lower side is free."""
    notes = (700, 1400) if who == 0 else (600, 300)
    return slide(*notes, 0.3, 0.7)


def part() -> np.ndarray:
    """A whistle: both go back to their places."""
    count = int(RATE * 0.4)
    t = np.arange(count) / RATE
    return soft(2500, count / RATE, 0.3, 0.02) * (
        0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 36 * t)))


def points(who: int, number: int) -> np.ndarray:
    """One note for each point: bells for you, falling buzzes for them."""
    if who == 0:
        return join(*(bell(784 * 2 ** (n * 4 / 12), 0.11, 0.9)
                      for n in range(number)), bell(1568, 0.2, 0.6))
    return join(*(pulse(247 * 2 ** (-n * 2 / 12), 0.11, 0.5, 0.4)
                  for n in range(number)), pulse(98, 0.2, 0.5, 0.4))


# ---- the match -----------------------------------------------------------
def get_set() -> np.ndarray:
    return join(soft(330, 0.08, 0.5), silence(0.1), soft(330, 0.08, 0.5))


def go() -> np.ndarray:
    return bell(1175, 0.2, 0.8)


def ring_bell() -> np.ndarray:
    """The end of a period: a long, low horn of three notes."""
    return mix(*(pulse(note, 0.8, 0.3, 0.3, 0.03)
                 for note in (185, 233, 277)))


def tick() -> np.ndarray:
    return pulse(2100, 0.025, 0.5, 0.1)


def victory() -> np.ndarray:
    return join(*(bell(note, 0.14, 0.8) for note in (523, 659, 784)),
                bell(1047, 0.7, 0.9))


def defeat() -> np.ndarray:
    return join(*(pulse(note, 0.16, 0.45, 0.4) for note in (392, 330, 294)),
                pulse(262, 0.5, 0.45, 0.4, 0.05))


# ---- the opening announcement --------------------------------------------
def intro_start() -> np.ndarray:
    walk = [part for n in range(8) for part in (
        rival_step(0, 1) if n % 2 else step(2), silence(0.17))]
    return join(ring_bell(), silence(0.2), *walk, contest(None))


def intro_end() -> np.ndarray:
    return join(beat(None), rival_choice("control"), my_choice("resist"),
                silence(0.1), swing(2, 0), silence(0.1), shift(0),
                silence(0.1), points(0, 2), ring_bell())
