#!/usr/bin/env python3
"""set_version.py — stamp the v2.0.0 version into emboldened fonts and write the release file names.

Only the name table (IDs containing "1.013") and head.fontRevision are changed; every other
table is copied byte-for-byte (fonts are opened lazily). Windows TTFs are re-compressed to woff2.

usage:
  python set_version.py --in-dir build_b3 --out-dir release_v2 [--in-tag noto3-moe-b3] [--version 2.0.0]
input : <in-dir>/Changzi-{S,W,Plain}-CJK-TC-Win-<in-tag>.ttf, <in-dir>/<v>/Noto{Sans,Serif}CJK-Regular-<v>.ttc
output: <out-dir>/Changzi-{V}-CJK-TC-Win-v<version>.ttf/.woff2, <out-dir>/Noto{Sans,Serif}CJK-Regular-<v>.ttc
"""
import argparse, os, re
from fontTools.ttLib import TTFont, TTCollection, woff2

VARIANT_NAMES = {'S': 'S', 'W': 'W', 'plain': 'Plain'}


def fix_names(f, version, internal):
    major, minor = version.split('.')[:2]
    head_ver = '%d.%03d' % (int(major), int(minor) * 100 if len(minor) == 1 else int(minor))  # 2.0 -> 2.000
    f['head'].fontRevision = float(head_ver)
    for n in f['name'].names:
        s = n.toUnicode(); t = s
        t = re.sub(r'^Version 1\.013', 'Version ' + head_ver, t)
        t = t.replace('1.013;', head_ver + ';').replace(' 1.0.1,', ' %s,' % version)
        t = t.replace('noto3 Noto-size', internal + ' Noto-size').replace('(Windows build, noto3)', '(Windows build, %s)' % internal)
        if t != s: n.string = t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--in-dir', required=True); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--in-tag', default='noto3-moe-b3'); ap.add_argument('--version', default='2.0.0')
    ap.add_argument('--variants', default='S,W,plain'); ap.add_argument('--no-woff2', action='store_true')
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    for v in a.variants.split(','):
        V = VARIANT_NAMES[v]
        f = TTFont(os.path.join(a.in_dir, 'Changzi-%s-CJK-TC-Win-%s.ttf' % (V, a.in_tag)), lazy=True)
        fix_names(f, a.version, a.in_tag)
        out = os.path.join(a.out_dir, 'Changzi-%s-CJK-TC-Win-v%s.ttf' % (V, a.version)); f.save(out); f.close()
        if not a.no_woff2: woff2.compress(out, out[:-4] + '.woff2')
        for fam in ('Sans', 'Serif'):
            c = TTCollection(os.path.join(a.in_dir, v, 'Noto%sCJK-Regular-%s.ttc' % (fam, v)), lazy=True)
            for face in c.fonts: fix_names(face, a.version, a.in_tag)
            c.save(os.path.join(a.out_dir, 'Noto%sCJK-Regular-%s.ttc' % (fam, v)), shareTables=True)
        print('done', v, flush=True)


if __name__ == '__main__':
    main()
