#!/usr/bin/env python3
"""Entrypoint for the make.fun grader (Python standard library only).

Copies the committed entry.png to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). No third-party imports: only os, shutil, sys.

Checks before the copy:
  * the source file exists next to this script;
  * its first 8 bytes are the PNG signature;
  * its size is at most 1 MiB (1_048_576 bytes).

The copy is atomic: bytes go to a temporary file in the destination
directory first, then os.replace() moves it into place, so the grader
never sees a half-written entry.png.
"""

import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def fail(message):
    print(f"main.py: error: {message}", file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        return fail(f"source not found: {src}")
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        return fail(f"entry.png is {size} bytes, over the 1 MiB cap")
    with open(src, "rb") as handle:
        head = handle.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        return fail("entry.png does not start with the PNG signature")

    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail(f"cannot create output directory {out_dir}: {exc}")
    if not os.access(out_dir, os.W_OK):
        return fail(f"output directory is not writable: {out_dir}")

    tmp = os.path.join(out_dir, ".entry.png.tmp")
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    except OSError as exc:
        return fail(f"copy failed: {exc}")
    print(f"main.py: wrote {dst} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
