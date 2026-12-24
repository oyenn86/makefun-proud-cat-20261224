#!/usr/bin/env python3
"""Write the wordless proud-cat illustration to /output/entry.png.

The picture: a smug orange tabby sits proudly beside an overturned
terracotta flowerpot, a leaf perched on its head, one muddy paw and a
trail of paw prints giving it away. No words; the cat did nothing wrong.

Contract: the bundled ``proud-cat.png`` next to this file is validated
(PNG signature, IHDR chunk, non-zero dimensions, 1 MiB size cap) and
then copied byte-for-byte to ``entry.png`` in the output directory.
The image itself is never re-encoded, so the artwork cannot drift.
"""

import os
import shutil
import struct
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "proud-cat.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# After the 8-byte signature, the first chunk must be IHDR:
# 4-byte length (always 13), the literal b"IHDR", then width/height
# as big-endian uint32 at offsets 16 and 20.
IHDR_LENGTH = 13
IHDR_TYPE_OFFSET = 12
MAX_BYTES = 1_048_576  # gate cap: 1 MiB


def check_source() -> None:
    """Fail loudly rather than hand the gate a broken or oversized image."""
    if not SOURCE.is_file():
        raise FileNotFoundError(f"bundled artwork missing: {SOURCE}")
    data = SOURCE.read_bytes()
    if not data:
        raise ValueError(f"{SOURCE.name} is empty")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{SOURCE.name} is not a PNG (bad signature)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{SOURCE.name} is {len(data)} bytes, over the 1 MiB cap")
    # Minimal structural check: first chunk is a 13-byte IHDR carrying
    # plausible dimensions, so a truncated file cannot slip through.
    if len(data) < 24:
        raise ValueError(f"{SOURCE.name} is truncated before IHDR dimensions")
    (chunk_length,) = struct.unpack(">I", data[8:12])
    if chunk_length != IHDR_LENGTH or data[IHDR_TYPE_OFFSET:16] != b"IHDR":
        raise ValueError(f"{SOURCE.name} has no valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        raise ValueError(f"{SOURCE.name} has zero dimensions ({width}x{height})")


def output_dir() -> Path:
    """Resolve where entry.png goes.

    ``ENTRY_OUTPUT_DIR`` overrides the location (used for local tests);
    otherwise prefer the gate's ``/output`` and fall back to a local
    ``output/`` folder when ``/output`` is not writable.
    """
    override = os.environ.get("ENTRY_OUTPUT_DIR")
    if override:
        path = Path(override)
        path.mkdir(parents=True, exist_ok=True)
        return path
    path = Path("/output")
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        path = Path("output")
        path.mkdir(parents=True, exist_ok=True)
    return path


def main() -> None:
    check_source()
    destination = output_dir() / "entry.png"
    # copyfile copies bytes only (no re-encode), preserving the artwork.
    shutil.copyfile(SOURCE, destination)


if __name__ == "__main__":
    main()
