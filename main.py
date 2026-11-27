#!/usr/bin/env python3
"""news-image-20261127 — copy the entry image to /output/entry.png.

Deterministic, stdlib-only. No network, no randomness, no timestamps.
The image itself (entry.png, 1024x1024) is the deliverable; this script
validates it and places a byte-identical copy at /output/entry.png.
"""

import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, "entry.png")
    destination = os.path.join(OUTPUT_DIR, OUTPUT_NAME)

    if not os.path.isfile(source):
        return fail(f"source image not found: {source}")

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail(f"cannot read {source}: {exc}")

    # (1) PNG magic bytes.
    if data[:8] != PNG_MAGIC:
        return fail("entry.png is not a PNG file (bad magic bytes)")

    # (2) IHDR dimensions, big-endian, bytes 16:24.
    if len(data) < 24:
        return fail("entry.png is too short to contain an IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        return fail(
            f"entry.png must be {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, "
            f"got {width}x{height}"
        )

    # (3) Size cap: 1 MiB.
    if len(data) > MAX_BYTES:
        return fail(
            f"entry.png is {len(data)} bytes, over the "
            f"{MAX_BYTES} byte limit"
        )

    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    except OSError as exc:
        return fail(f"cannot create {OUTPUT_DIR}: {exc}")

    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        return fail(f"cannot write {destination}: {exc}")

    print(
        f"wrote {destination} ({len(data)} bytes, "
        f"{width}x{height} PNG, byte-identical to entry.png)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
