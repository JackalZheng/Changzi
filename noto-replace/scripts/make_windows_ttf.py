#!/usr/bin/env python3
"""Make Windows-oriented single-face TTFs (and WOFF2) from the TC face of a noto3 build.
Why separate names: Windows (GDI font cache / FontCache service / per-process caches) keys on the face name.
Builds (plain / -S / -W) used to share the identical face name 'Changzi CJK TC' but have different glyph orders
(S has 3 extra leading glyphs) -> Explorer mixed glyph ids from one with outlines from the other (+3 shift).
Every variant/build now gets its own family name, unique-ID (nameID 3) and file name.
Metrics match Noto Sans CJK (hhea 1160/-288, typo 880/-120, win 1160/288, fsSelection REGULAR only).

Also writes a WOFF2 sibling for web / UserScript use (same glyphs & names as the TTF; requires brotli).

usage: make_windows_ttf.py <build out dir> <variant: plain|S|W> <dest dir> [face index 0-4, default 3]
"""
import sys, os, datetime
from fontTools.ttLib import TTFont, newTable
out, variant, dest = sys.argv[1:4]
idx = int(sys.argv[4]) if len(sys.argv) > 4 else 3
FACE = ['JP', 'KR', 'SC', 'TC', 'HK'][idx]
ZH = {'JP': '日', 'KR': '韓', 'SC': '簡', 'TC': '繁', 'HK': '港'}[FACE]
V = {'plain': ('Changzi Plain CJK', '常字 plain CJK', 'ChangziPlainCJK', 'Changzi-Plain-CJK'),
     'S': ('Changzi-S CJK', '常字-S CJK', 'ChangziSCJK', 'Changzi-S-CJK'),
     'W': ('Changzi-W CJK', '常字-W CJK', 'ChangziWCJK', 'Changzi-W-CJK')}[variant]
fam_en, fam_zh, ps, fn = '%s %s' % (V[0], FACE), '%s %s' % (V[1], ZH), '%s%s-Regular' % (V[2], FACE), '%s-%s-Win.ttf' % (V[3], FACE)
assert len(fam_en) <= 31 and len(fam_zh) <= 31, (fam_en, fam_zh)
os.makedirs(dest, exist_ok=True)
f = TTFont(os.path.join(out, 'faces', 'sans_%d.ttf' % idx))
old = f['name']
keep = {r.nameID: r.toUnicode() for r in old.names if r.nameID in (0, 10, 13, 14)}
n = newTable('name'); n.names = []
stamp = datetime.date.today().strftime('%Y%m%d')
uid = '1.013;%s;win-%s' % (ps, stamp)
for nid, val in keep.items(): n.setName(val, nid, 3, 1, 0x409)
for lid, fam in [(0x409, fam_en)] + [(l, fam_zh) for l in (0x404, 0x804, 0xC04, 0x1004, 0x1404, 0x411, 0x412)]:
    n.setName(fam, 1, 3, 1, lid); n.setName('Regular', 2, 3, 1, lid); n.setName(fam, 4, 3, 1, lid)
n.setName(uid, 3, 3, 1, 0x409); n.setName('Version 1.013 (Windows build, noto3)', 5, 3, 1, 0x409); n.setName(ps, 6, 3, 1, 0x409)
f['name'] = n
f['head'].fontRevision = 1.013
o = f['OS/2']
o.ulCodePageRange1 |= (1 << 0) | (1 << 17) | (1 << 18) | (1 << 19) | (1 << 20)  # Latin1, CP932, CP936, CP949, CP950
f['head'].macStyle = 0
# noto3 metrics = Noto Sans CJK exactly: hhea 1160/-288/0, sTypo 880/-120/0, usWin 1160/288, USE_TYPO_METRICS off (like Noto).
h = f['hhea']; h.ascent, h.descent, h.lineGap = 1160, -288, 0
o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = 880, -120, 0
o.usWinAscent, o.usWinDescent = 1160, 288
o.fsSelection = 0x0040  # REGULAR
p = os.path.join(dest, fn)
f.save(p)
print(p, os.path.getsize(p), fam_en, '|', fam_zh)
# WOFF2 counterpart for web / UserScript (@font-face); same content as the TTF, compressed.
woff2_path = os.path.splitext(p)[0] + '.woff2'
f.flavor = 'woff2'
f.save(woff2_path)
print(woff2_path, os.path.getsize(woff2_path), fam_en, '|', fam_zh)
