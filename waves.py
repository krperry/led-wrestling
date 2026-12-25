"""Tools for making sounds from arithmetic. There are no recordings here.

Every sound is a numpy array of numbers from -1 to 1. A game's own sounds are
in sounds.py, built from these.
"""
import numpy as np

RATE = 44100
SIDE_WORDS = {0: "straight ahead", 1: "near", 2: "farther", 3: "far"}


def envelope(count: int, fade: float) -> np.ndarray:
    ramp = min(count // 2, max(1, int(RATE * fade)))
    shape = np.ones(count)
    shape[:ramp] = np.linspace(0, 1, ramp)
    shape[count - ramp:] = np.linspace(1, 0, ramp)
    return shape


def pulse(frequency: float, seconds: float, volume: float = 0.5,
          duty: float = 0.5, fade: float = 0.002) -> np.ndarray:
    """The buzzy one-bit sound of old handhelds, built without aliasing."""
    t = np.arange(int(RATE * seconds)) / RATE
    wave = np.zeros_like(t)
    for n in range(1, 40):
        if frequency * n > 12000:
            break
        wave += np.sin(np.pi * n * duty) / n * np.cos(
            2 * np.pi * frequency * n * t)
    return wave * envelope(len(t), fade) * volume


def soft(frequency: float, seconds: float, volume: float = 0.5,
         fade: float = 0.004) -> np.ndarray:
    """A round tone."""
    t = np.arange(int(RATE * seconds)) / RATE
    wave = np.sin(2 * np.pi * frequency * t) + 0.3 * np.sin(
        4 * np.pi * frequency * t)
    return wave * envelope(len(t), fade) * volume * 0.8


def bell(frequency: float, seconds: float,
         volume: float = 0.5) -> np.ndarray:
    """A struck tone that dies away."""
    t = np.arange(int(RATE * seconds)) / RATE
    wave = np.sin(2 * np.pi * frequency * t) + 0.5 * np.sin(
        2 * np.pi * frequency * 2.76 * t) * np.exp(-9 * t / seconds)
    return (wave * np.exp(-4 * t / seconds)
            * envelope(len(t), 0.003) * volume * 0.7)


def slide(start: float, end: float, seconds: float, volume: float = 0.5,
          fade: float = 0.005) -> np.ndarray:
    """A tone that glides from one pitch to another."""
    count = int(RATE * seconds)
    pitch = np.geomspace(start, end, count)
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    wave = np.sin(phase) + 0.3 * np.sin(2 * phase)
    return wave * envelope(count, fade) * volume * 0.8


def noise(seconds: float, volume: float, fade: float = 0.004,
          smooth: int = 1) -> np.ndarray:
    """A hiss. Smoothing over more samples makes it duller."""
    count = int(RATE * seconds)
    wave = np.random.default_rng(1978).uniform(-1, 1, count + smooth)
    wave = np.convolve(wave, np.ones(smooth) / smooth ** 0.5, "valid")
    return wave[:count] * envelope(count, fade) * volume


def silence(seconds: float) -> np.ndarray:
    return np.zeros(int(RATE * seconds))


def join(*waves: np.ndarray) -> np.ndarray:
    return np.concatenate(waves)


def mix(*waves: np.ndarray) -> np.ndarray:
    """Play several at once."""
    out = np.zeros(max(len(wave) for wave in waves))
    for wave in waves:
        out[:len(wave)] += wave
    return out


def fall_off(wave: np.ndarray, low: float = 0.0) -> np.ndarray:
    return wave * np.linspace(1, low, len(wave))


# ---- left and right ------------------------------------------------------
def zone(side: float, reach: int = 3) -> int:
    """How far to one side, in three steps. 0 is straight ahead."""
    if not side:
        return 0
    steps = min(3, max(1, int(np.ceil(abs(side) * 3 / reach - 1e-9))))
    return steps if side > 0 else -steps


def with_ticks(wave: np.ndarray, side: float, reach: int = 3) -> np.ndarray:
    """Left and right for one ear or one speaker.

    Low ticks BEFORE the sound mean left. High ticks AFTER it mean right. One
    to three ticks tell how far. No ticks mean straight ahead.
    """
    steps = zone(side, reach)
    ticks = [part for _ in range(abs(steps)) for part in
             (pulse(260 if steps < 0 else 1900, 0.018, 0.45, 0.3),
              silence(0.022))]
    if steps < 0:
        return join(*ticks, wave)
    if steps > 0:
        return join(wave, silence(0.025), *ticks)
    return wave


def stereo(wave: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Place a mono wave between the left ear (-1) and the right ear (1)."""
    if wave.ndim == 2:
        return wave
    angle = (pan + 1) * np.pi / 4
    return np.column_stack((wave * np.cos(angle), wave * np.sin(angle)))


def to_pcm(wave: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """The 16-bit stereo array pygame wants."""
    both = stereo(wave, pan)
    return (np.clip(both, -1, 1) * 32000).astype(np.int16).copy(order="C")


# ---- the menus -----------------------------------------------------------
def move() -> np.ndarray:
    return soft(600, 0.015, 0.25)


def choose() -> np.ndarray:
    return join(soft(600, 0.03, 0.3), soft(900, 0.04, 0.3))


def not_now() -> np.ndarray:
    """That key does nothing at the moment."""
    return soft(75, 0.12, 0.7)


def count_in(last: bool = False) -> np.ndarray:
    """Three of these come before a stopped game goes on."""
    return bell(1320 if last else 880, 0.12, 0.4)
