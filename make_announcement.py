"""Makes assets/welcome.wav, the opening announcement.

    uv run make_announcement.py                   Windows speech
    uv run make_announcement.py --voice take.wav --call shout.wav
                                                  your own recordings

The words are in assets/announcement.txt. The last paragraph is the call, and
the rest comes before it. The sounds around the voice are made in sounds.py,
by intro_start() and intro_end(). There is no music.
"""
import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

import sounds
from waves import RATE, envelope

ROOT = Path(__file__).parent
WORDS = ROOT / "assets" / "announcement.txt"


def script() -> tuple[str, str]:
    parts = WORDS.read_text(encoding="utf-8").strip().split("\n\n")
    parts = [" ".join(part.split()) for part in parts]
    return " ".join(parts[:-1]), parts[-1]


def windows_speech(text: str, voice: str, rate: int) -> np.ndarray:
    """Speak into a file with the speech that comes with Windows."""
    with tempfile.TemporaryDirectory() as folder:
        words, out = Path(folder) / "words.txt", Path(folder) / "voice.wav"
        words.write_text(text, encoding="utf-8")
        # Paths and the voice name go in as arguments, not as script text.
        speak = Path(folder) / "speak.ps1"
        speak.write_text(
            "param($Words, $Out, $Voice, $Rate)\n"
            "Add-Type -AssemblyName System.Speech\n"
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
            "$s.SelectVoice($Voice)\n$s.Rate = $Rate\n"
            "$s.SetOutputToWaveFile($Out)\n"
            "$s.Speak([IO.File]::ReadAllText($Words))\n$s.Dispose()\n")
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(speak), str(words), str(out), voice, str(rate)],
            check=True)
        return read(out)


def read(path: Path) -> np.ndarray:
    """A 16-bit WAV file as a mono wave at our own rate."""
    with wave.open(str(path)) as file:
        if file.getsampwidth() != 2:
            raise SystemExit(f"{path} must be a 16-bit WAV file")
        data = np.frombuffer(file.readframes(file.getnframes()), "<i2")
        data = data.reshape(-1, file.getnchannels()).mean(axis=1) / 32768
        rate = file.getframerate()
    count = int(len(data) * RATE / rate)
    data = np.interp(np.arange(count) * rate / RATE, np.arange(len(data)),
                     data)
    loud = np.flatnonzero(np.abs(data) > 0.01)
    data = data[loud[0]:loud[-1] + 1]
    return data / np.abs(data).max()


def echo(voice: np.ndarray) -> np.ndarray:
    """A large room answers the announcer."""
    out = np.append(voice, np.zeros(int(RATE * 0.5)))
    for delay, level in ((0.11, 0.2), (0.24, 0.1), (0.37, 0.05)):
        start = int(RATE * delay)
        out[start:start + len(voice)] += voice * level
    return out


def build(speech: np.ndarray, call: np.ndarray) -> np.ndarray:
    """Sounds, the words, the call, then more sounds."""
    parts = ((sounds.intro_start(), 0.55, -0.2), (echo(speech), 0.8, 0.0),
             (echo(call), 0.95, -0.35), (sounds.intro_end(), 0.6, 0.0))
    track = np.zeros(0)
    for part, level, shift in parts:      # shift overlaps the part before
        start = max(0, len(track) + int(RATE * shift))
        track = np.append(track, np.zeros(max(
            0, start + len(part) - len(track))))
        track[start:start + len(part)] += part * level
    track *= envelope(len(track), 0.1)
    return track / np.abs(track).max() * 0.85


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--voice", type=Path,
                        help="a 16-bit WAV recording of the words")
    parser.add_argument("--call", type=Path,
                        help="a 16-bit WAV recording of the call")
    parser.add_argument("--speaker", default="Microsoft David Desktop",
                        help="the Windows voice to use")
    parser.add_argument("--rate", type=int, default=0,
                        help="how fast Windows speaks, from -10 to 10")
    parser.add_argument("--out", type=Path,
                        default=ROOT / "assets" / "welcome.wav")
    options = parser.parse_args()
    words, call = script()
    speech = (read(options.voice) if options.voice else
              windows_speech(words, options.speaker, options.rate))
    shout = (read(options.call) if options.call else
             windows_speech(call, options.speaker, options.rate - 1))
    track = build(speech, shout)
    with wave.open(str(options.out), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((track * 32767).astype("<i2").tobytes())
    print(f"{options.out}: {len(track) / RATE:.1f} seconds")


if __name__ == "__main__":
    main()
