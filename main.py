#!/usr/bin/env python3
"""Write the wordless proud-cat illustration to /output/entry.png.

The picture: a smug orange tabby sits proudly beside an overturned
terracotta flowerpot, a leaf perched on its head, one muddy paw and a
trail of paw prints giving it away. No words; the cat did nothing wrong.
"""

import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "proud-cat.png"


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # gate cap: 1 MiB


def check_source() -> None:
    """Fail loudly rather than hand the gate a broken or oversized image."""
    data = SOURCE.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{SOURCE.name} is not a PNG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{SOURCE.name} is {len(data)} bytes, over the 1 MiB cap")


def main() -> None:
    check_source()
    output_dir = Path("/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, output_dir / "entry.png")


if __name__ == "__main__":
    main()
