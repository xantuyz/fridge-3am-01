#!/usr/bin/env python3
"""Entrypoint for 'One Image: The Fridge at 3 A.M.' (program/v1, python3.13).

The image is rendered at build time by render.py (Pillow) and shipped in
this repository as entry.png. This entrypoint is stdlib-only: it copies the
pre-rendered entry.png into the grader's output directory and verifies the
result is a whole PNG within the gate caps (<= 1 MiB, 1024x1024).

Usage: python3 main.py [<output-dir>]
  - output dir defaults to $MAKEFUN_OUTPUT_DIR, then /output.
  - writes <output-dir>/entry.png with mode 0644.
"""
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_W = 1024
EXPECTED_H = 1024

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def output_dir():
    if len(sys.argv) > 1:
        return sys.argv[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def verify_png(path):
    """Check the file is a whole PNG with the expected dimensions.

    Reads the 8-byte signature, the IHDR chunk and the trailing IEND chunk
    (stdlib struct) -- no image library needed, so this runs in the grader
    sandbox too. Returns an error string, or None when the file is fine.
    """
    try:
        with open(path, "rb") as f:
            head = f.read(33)
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 12), os.SEEK_SET)
            tail = f.read(12)
    except OSError as exc:
        return f"cannot read {path}: {exc}"
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        return f"{path}: not a PNG file (bad signature)"
    length, ctype = struct.unpack(">I4s", head[8:16])
    if ctype != b"IHDR" or length != 13:
        return f"{path}: first chunk is not IHDR"
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        return f"{path}: dimensions {width}x{height}, expected 1024x1024"
    if tail != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        return f"{path}: truncated PNG (no IEND trailer)"
    return None


def main():
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(SRC):
        print(f"error: bundled image not found: {SRC}", file=sys.stderr)
        return 1
    err = verify_png(SRC)
    if err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    # Copy via an explicit fd so the file mode is 0644 whatever the umask is.
    with open(SRC, "rb") as src:
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
        try:
            os.fchmod(fd, 0o644)
            with os.fdopen(fd, "wb", closefd=False) as out:
                shutil.copyfileobj(src, out)
        finally:
            os.close(fd)
    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the 1 MiB cap", file=sys.stderr)
        return 1
    err = verify_png(dst)
    if err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({size} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
