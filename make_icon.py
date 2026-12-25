"""Makes assets/icon.ico from the drawing in picture.py.

    uv run make_icon.py
"""
import io
import struct
from pathlib import Path

import pygame

from picture import draw_icon

SIZES = (16, 32, 48, 256)


def main() -> None:
    big = pygame.Surface((1024, 1024), pygame.SRCALPHA)
    draw_icon(big)
    pictures = []
    for size in SIZES:
        file = io.BytesIO()
        pygame.image.save(pygame.transform.smoothscale(big, (size, size)),
                          file, "icon.png")
        pictures.append(file.getvalue())
    # An icon file is a short list of sizes followed by the PNG pictures.
    data = struct.pack("<HHH", 0, 1, len(SIZES))
    start = len(data) + 16 * len(SIZES)
    for size, picture in zip(SIZES, pictures):
        data += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32,
                            len(picture), start)
        start += len(picture)
    path = Path(__file__).parent / "assets" / "icon.ico"
    path.write_bytes(data + b"".join(pictures))
    print(path)


if __name__ == "__main__":
    main()
