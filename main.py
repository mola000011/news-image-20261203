#!/usr/bin/env python3
"""Copy the committed entry.png to the output directory.

Standard library only: the PNG header is checked by parsing the IHDR
chunk directly, no image library needed.
"""
import hashlib
import os
import struct
import sys

MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT = 1048576


def read_png(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != MAGIC:
        sys.exit("entry.png is not a PNG")
    if len(data) > LIMIT:
        sys.exit("entry.png is over 1 MiB")
    if data[12:16] != b"IHDR":
        sys.exit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        sys.exit("entry.png is over 1024x1024")
    return data, width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    data, width, height = read_png(src)
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    print("entry.png %d bytes %dx%d sha256=%s"
          % (len(data), width, height, hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
