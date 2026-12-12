#!/usr/bin/env python3
"""Make Windows-oriented single-face TTFs from the TC face of a build.

Why separate names: Windows (GDI font cache / FontCache service / per-process caches) keys on the face name.
Two builds (-S / plain) used to share the identical face name 'Changzi CJK TC' but have different glyph orders
(S has 3 extra leading glyphs) -> Explorer mixed glyph ids from one with outlines from the other (+3 shift).
Every variant/build now gets its own family name, unique-ID (nameID 3) and file name.

Usage: make_windows_ttf.py <build out dir> <variant: plain|S> <dest dir> [face index 0-4, default 3]
"""
import sys, os, datetime
from fontTools.ttLib import TTFont, newTable

out, variant, dest = sys.argv[1:4]
idx = int(sys.argv[4]) if len(sys.argv) > 4 else 3
FACE = ['JP', 'KR', 'SC', 'TC', 'HK'][idx]
ZH = {'JP': '日', 'KR': '韓', 'SC': '簡', 'TC': '繁', 'HK': '港'}[FACE]

if variant == 'plain':
    fam_en, fam_zh, ps = 'Changzi Plain CJK %s' % FACE, '常字 plain CJK %s' % ZH, 'ChangziPlainCJK%s-Regular' % FACE
    fn = 'Changzi-Plain-CJK-%s-Win.ttf' % FACE
else:
    fam_en, fam_zh, ps = 'Changzi S CJK %s' % FACE, '常字-S CJK %s' % ZH, 'ChangziSCJK%s-Regular' % FACE
    fn = 'Changzi-S-CJK-%s-Win.ttf' % FACE

assert len(fam_en) <= 31 and len(fam_zh) <= 31, (fam_en, fam_zh)
os.makedirs(dest, exist_ok=True)

f = TTFont(os.path.join(out, 'faces', 'sans_%d.ttf' % idx))
old = f['name']
keep = {r.nameID: r.toUnicode() for r in old.names if r.nameID in (0, 10, 13, 14)}

n = newTable('name')
n.names = []
stamp = datetime.date.today().strftime('%Y%m%d')
uid = '1.012;%s;win-%s' % (ps, stamp)

for nid, val in keep.items(): 
    n.setName(val, nid, 3, 1, 0x409)

for lid, fam in [(0x409, fam_en)] + [(l, fam_zh) for l in (0x404, 0x804, 0xC04, 0x1004, 0x1404, 0x411, 0x412)]:
    n.setName(fam, 1, 3, 1, lid)
    n.setName('Regular', 2, 3, 1, lid)
    n.setName(fam, 4, 3, 1, lid)

n.setName(uid, 3, 3, 1, 0x409)
n.setName('Version 1.012 (Windows build)', 5, 3, 1, 0x409)
n.setName(ps, 6, 3, 1, 0x409)

f['name'] = n
f['head'].fontRevision = 1.012

# Option 1A: unify hhea / sTypo / usWin (1044/-282/0) + USE_TYPO_METRICS
o = f['OS/2']
if o.version < 4:
    o.version = 4
o.fsSelection = 0x00c0  # REGULAR | USE_TYPO_METRICS
o.sTypoAscender = 1044
o.sTypoDescender = -282
o.sTypoLineGap = 0
o.usWinAscent = 1044
o.usWinDescent = 282
# CP932 / CP936 / CP949 / CP950 (+ Latin 1)
o.ulCodePageRange1 |= (1 << 0) | (1 << 17) | (1 << 18) | (1 << 19) | (1 << 20)

h = f['hhea']
h.ascent = 1044
h.descent = -282
h.lineGap = 0

v = f['vhea']
v.ascent = 500
v.descent = -500
v.lineGap = 0

f['head'].macStyle = 0

p = os.path.join(dest, fn)
f.save(p)
print(p, os.path.getsize(p), fam_en, '|', fam_zh)
