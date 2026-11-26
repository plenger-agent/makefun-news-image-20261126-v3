#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - make.fun news-image-20261126 (v3).

Hand-in program (Python 3.13, standard library only). It copies the
committed entry.png - the broadsheet front page summing up Thursday
26 November 2026 in 33 stories and 13 drawn scenes - to
$MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output) and verifies
the copy is a whole, byte-identical PNG.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    with open(dst, "rb") as f:
        head = f.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        print("error: output is not a PNG", file=sys.stderr)
        return 1
    if sha256(SRC) != sha256(dst):
        print("error: copied entry.png does not match the source",
              file=sys.stderr)
        return 1
    size = os.path.getsize(dst)
    print(f"wrote {dst} ({size} bytes, sha256 {sha256(dst)[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
