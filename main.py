#!/usr/bin/env python3
"""Copy the pre-rendered Scarlet Ledger Six front page to the output dir.

Standard library only: the grader image has nothing installed, so the
image is rendered at build time by gen.py and shipped as entry.png.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)
    print("wrote", dst)


if __name__ == "__main__":
    main()
