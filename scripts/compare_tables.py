#!/usr/bin/env python3
"""逐表比對兩個 TTF 的原始位元組，列出相同／不同的表。

用法：compare_tables.py A.ttf B.ttf [--ignore name,head]
結束碼：0 = 除 --ignore 之外所有表逐位元組相同；1 = 有差異。
"""
import argparse
import hashlib
import sys

from fontTools.ttLib import TTFont


def raw_tables(path):
    f = TTFont(path, lazy=True)
    out = {}
    for tag in f.reader.keys():
        out[tag] = hashlib.sha256(f.reader[tag]).hexdigest()
    f.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--ignore", default="")
    args = ap.parse_args()
    ignore = {t for t in args.ignore.split(",") if t}
    ta, tb = raw_tables(args.a), raw_tables(args.b)
    bad = 0
    for tag in sorted(set(ta) | set(tb)):
        if tag not in ta or tag not in tb:
            print(f"  {tag!r:8} MISSING in {'A' if tag not in ta else 'B'}")
            bad += tag not in ignore
        elif ta[tag] == tb[tag]:
            print(f"  {tag!r:8} same")
        else:
            mark = "differs (ignored)" if tag in ignore else "DIFFERS"
            print(f"  {tag!r:8} {mark}")
            bad += tag not in ignore
    print("RESULT:", "IDENTICAL (except ignored)" if bad == 0 else f"{bad} table(s) differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
