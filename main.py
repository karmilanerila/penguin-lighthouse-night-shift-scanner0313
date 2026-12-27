#!/usr/bin/env python3
"""Produce the entry image and enforce the official format gate.

Official brief limits: /output/entry.png, PNG or JPEG,
at most 1024x1024 pixels and at most 1 MiB (1048576 bytes).
Standard library only (the grading image has no PIL): the shipped
entry.png is already rendered at 1024x1024; this program copies it
to the output path and validates format, dimensions and byte size
of the actual output file, failing loudly on any violation.
"""
import os
import shutil
import struct
import sys

MAX_DIM = 1024
MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or not head.startswith(PNG_MAGIC):
        raise SystemExit("output is not a PNG file")
    if head[12:16] != b"IHDR":
        raise SystemExit("PNG missing IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(here, "output")
        os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    if os.path.abspath(src) != os.path.abspath(out):
        shutil.copyfile(src, out)

    width, height = png_dimensions(out)
    size = os.path.getsize(out)
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}")
    if size > MAX_BYTES:
        raise SystemExit(f"size {size} exceeds {MAX_BYTES} bytes")
    print(f"entry.png PNG {width}x{height} {size} bytes PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
