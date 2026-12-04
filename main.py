#!/usr/bin/env python3
"""Entrypoint for news-image-20261203: THE DAY IN NUMBERS.

The graded artifact is the finished entry.png shipped next to this file:
a numbers-first ledger of Thursday 3 December 2026 — one hero number, a
band of four big numbers, six dated story cards, three briefs, and a DATE
CHECK strip that dates every story. The image is rendered ahead of time
by generate_image.py from headlines.json (sources in SOURCES.md); this
entrypoint only copies the shipped PNG into the output directory, using
nothing but the standard library, so the run cannot fail on fonts,
rendering, or data files.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    if not os.path.isfile(SOURCE):
        print("error: shipped entry.png not found: %s" % SOURCE,
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dst)
    with open(dst, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print("wrote %s (%d bytes) sha256=%s"
          % (dst, os.path.getsize(dst), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
