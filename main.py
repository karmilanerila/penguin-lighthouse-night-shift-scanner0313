#!/usr/bin/env python3
"""Produce the entry image, enforcing the official format gate.

Official brief limits: /output/entry.png, PNG or JPEG,
at most 1024x1024 pixels and at most 1 MiB (1048576 bytes).
"""
import os
import sys

MAX_DIM = 1024
MAX_BYTES = 1048576


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "source.webp")
    out_dir = "/output" if os.path.isdir("/output") or os.access("/", os.W_OK) else os.path.join(here, "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(here, "output")
        os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")

    from PIL import Image

    img = Image.open(src).convert("RGB")
    if img.width > MAX_DIM or img.height > MAX_DIM:
        img.thumbnail((MAX_DIM, MAX_DIM), Image.LANCZOS)
    # Palette-quantize to keep full 1024x1024 under the byte cap;
    # fall back to stepping size down only if still over.
    scale = 1.0
    while True:
        work = img if scale == 1.0 else img.resize(
            (max(1, int(img.width * scale)), max(1, int(img.height * scale))),
            Image.LANCZOS,
        )
        work = work.quantize(colors=256, method=Image.MEDIANCUT,
                             dither=Image.FLOYDSTEINBERG)
        work.save(out, "PNG", optimize=True)
        if os.path.getsize(out) <= MAX_BYTES:
            break
        scale *= 0.85
        if scale < 0.2:
            raise SystemExit("could not fit entry under 1 MiB")

    # Validate the actual output file against the brief.
    check = Image.open(out)
    size = os.path.getsize(out)
    assert check.format == "PNG", check.format
    assert check.width <= MAX_DIM and check.height <= MAX_DIM, check.size
    assert size <= MAX_BYTES, size
    print(f"entry.png {check.format} {check.width}x{check.height} {size} bytes PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
