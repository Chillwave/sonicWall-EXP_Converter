#!/usr/bin/env python3
"""
exp2txt.py — Decode SonicWall .exp backup files to readable key=value text.

Usage:
    python3 exp2txt.py <file.exp>                  # writes file.txt next to it
    python3 exp2txt.py <file.exp> -o /some/dir     # writes to specific directory
    python3 exp2txt.py *.exp                        # batch convert multiple files
    python3 exp2txt.py /path/to/configs/ -r        # recursively find all .exp files
"""

import argparse
import sys
from pathlib import Path

from sw_decode import decode_exp_text, parse_exp


def convert(exp_path: Path, out_dir: Path | None = None) -> Path:
    data     = exp_path.read_bytes()
    text     = decode_exp_text(data)
    serial, name = parse_exp(data)

    dest = (out_dir or exp_path.parent) / (exp_path.stem + ".txt")
    dest.write_text(text, encoding="utf-8")
    return dest


def main():
    ap = argparse.ArgumentParser(description="Decode SonicWall .exp files to readable text")
    ap.add_argument("inputs", nargs="+", help=".exp file(s) or directory")
    ap.add_argument("-o", "--output", default=None,
                    help="Output directory (default: same folder as each .exp)")
    ap.add_argument("-r", "--recursive", action="store_true",
                    help="Recursively find .exp files if a directory is given")
    args = ap.parse_args()

    out_dir = Path(args.output) if args.output else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    files: list[Path] = []
    for inp in args.inputs:
        p = Path(inp)
        if p.is_dir():
            pattern = "**/*.exp" if args.recursive else "*.exp"
            files.extend(sorted(p.glob(pattern)))
        elif p.suffix.lower() == ".exp":
            files.append(p)
        else:
            print(f"  Skipping (not .exp): {p}")

    if not files:
        sys.exit("No .exp files found.")

    ok = fail = 0
    for f in files:
        try:
            dest = convert(f, out_dir)
            serial, name = parse_exp(f.read_bytes())
            tag = f"{name or serial or '?'}"
            print(f"  ✓ {f.name}  →  {dest.name}  [{tag}]")
            ok += 1
        except Exception as e:
            print(f"  ✗ {f.name}  →  {e}")
            fail += 1

    print(f"\n  {ok} converted, {fail} failed")


if __name__ == "__main__":
    main()
