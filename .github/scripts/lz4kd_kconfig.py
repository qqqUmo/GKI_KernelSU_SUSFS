#!/usr/bin/env python3
"""Kconfig fix-ups for the LZ4KD feature.

The topnotchfreaks patch was cut against a tree whose lib/Kconfig layout
differs from ACK 5.15-lts, and its upstream zram Kconfig has no LZ4KD entry
for the default-compressor choice. This applies those edits by hand.

Usage (from kernel/common): lz4kd_kconfig.py lib|zram [...]
"""

import pathlib
import re
import sys


def edit(path, marker, pattern, repl, what):
    p = pathlib.Path(path)
    s = p.read_text()
    if marker in s:
        return
    s, n = re.subn(pattern, repl, s, count=1)
    if n != 1:
        sys.exit(f"ERROR: {what}: pattern not found in {path}")
    p.write_text(s)


def main():
    for arg in sys.argv[1:]:
        if arg == "lib":
            edit("lib/Kconfig", "config LZ4KD_COMPRESS",
                 r"(config LZ4HC_COMPRESS\n\ttristate\n)",
                 r"\1\nconfig LZ4KD_COMPRESS\n\ttristate\n",
                 "LZ4KD_COMPRESS")
            edit("lib/Kconfig", "config LZ4KD_DECOMPRESS",
                 r"(config LZ4_DECOMPRESS\n\ttristate\n)",
                 r"\1\nconfig LZ4KD_DECOMPRESS\n\ttristate\n",
                 "LZ4KD_DECOMPRESS")
        elif arg == "zram":
            edit("drivers/block/zram/Kconfig", "config ZRAM_DEF_COMP_LZ4KD",
                 r'(config ZRAM_DEF_COMP_LZ4HC\n\tbool "lz4hc"\n\tdepends on CRYPTO_LZ4HC\n)',
                 r'\1\nconfig ZRAM_DEF_COMP_LZ4KD\n\tbool "lz4kd"\n\tdepends on CRYPTO_LZ4KD\n',
                 "ZRAM_DEF_COMP_LZ4KD")
            edit("drivers/block/zram/Kconfig", 'default "lz4kd" if ZRAM_DEF_COMP_LZ4KD',
                 r'(\tdefault "lz4hc" if ZRAM_DEF_COMP_LZ4HC\n)',
                 r'\1\tdefault "lz4kd" if ZRAM_DEF_COMP_LZ4KD\n',
                 "ZRAM_DEF_COMP default")
        else:
            sys.exit(f"ERROR: unknown argument '{arg}' (expected lib or zram)")


if __name__ == "__main__":
    main()
