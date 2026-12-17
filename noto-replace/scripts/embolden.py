#!/usr/bin/env python3
"""embolden.py — Changzi-NotoReplace v2.0.0 stroke compensation (internal name: noto3-moe-b3).

noto3 scales CJK glyphs by 0.905, which thins strokes by ~10%. This script emboldens the
noto3-moe outlines outward:
  * CJK group  : +3 font units per side (stroke width +6)
  * Latin group: half of the CJK value (+1.5 per side)
Per-glyph fallback ladder 3 -> 2.5 -> 2 -> 1.5 -> 1 -> 0 (Latin = half). A step is rejected when:
  * the number of outer contours or holes changes (holes close / strokes merge), or
  * the smallest hole shrinks below 30% of its original area, or
  * the resulting net ink area is < original (x0.998 tolerance) or > 2.5x original.
(With these rules U+898C 覌 and U+7174 煴 end at +1, exactly as in the v2.0.0 release.)

Advance widths are unchanged; lsb = new xMin; vertical origin (tsb + yMax) is preserved.
Overlaps are removed (skia-pathops union), TrueType winding (clockwise outer).
cmap, GSUB, names and all other tables are left as they are; sources are only read.

Input (--src-dir): the noto3-moe release assets
  Changzi-{S,W,Plain}-CJK-TC-Win-noto3-moe.ttf
  Noto{Sans,Serif}CJK-Regular-{S,W,plain}.ttc
Output (--out-dir):
  Changzi-{V}-CJK-TC-Win-<tag>.ttf  and  <v>/Noto{Sans,Serif}CJK-Regular-<v>.ttc

usage:
  python embolden.py --src-dir moe_release --out-dir build_b3 [--variants S,W,plain] [--tag noto3-moe-b3]
                     [--cache-dir build_b3/cache] [--jobs 8] [--limit N]
requires: fonttools, skia-pathops
"""
import argparse, os, hashlib, pickle, json, collections, time
from multiprocessing import Pool
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
import pathops
from pathops import Path, PathPen, LineCap, LineJoin, PathOp

LADDER = [3, 2.5, 2, 1.5, 1]   # CJK offsets per side (font units); 0 = keep original
LAT = 0.5                      # Latin factor
TOUCH = 0.5                    # baseline topology measured at +0.5 (strokes < ~1 unit apart already touch)
MITER = 3.0
MIN_HOLE_RATIO = 0.3
SLIVER = 4.0                   # ignore contours smaller than this area
AREA_MIN, AREA_MAX = 0.998, 2.5
VARIANT_NAMES = {'S': 'S', 'W': 'W', 'plain': 'Plain'}


def groups(wt, jp_cmap):
    """Replicates the noto3 resize grouping: advance >= 900 or a CJK code point
    (TC + JP cmaps) -> 'C', else 'L'; propagated through GSUB substitutions."""
    hm = wt['hmtx'].metrics; order = wt.getGlyphOrder(); revc = collections.defaultdict(set)
    for m in (wt.getBestCmap(), jp_cmap):
        for cp, n in m.items(): revc[n].add(cp)
    def cjk_cp(cp): return cp >= 0x2E80 and not (0xFB00 <= cp <= 0xFB4F) or 0xFF61 <= cp <= 0xFFEF
    grp = {}
    for n in order:
        if hm[n][0] >= 900: grp[n] = 'C'
        elif revc.get(n): grp[n] = 'C' if any(cjk_cp(c) for c in revc[n]) else 'L'
    edges = []
    for L in wt['GSUB'].table.LookupList.Lookup:
        for st in L.SubTable:
            t = L.LookupType
            if t == 7: st = st.ExtSubTable; t = st.LookupType
            if t == 1: edges += list(st.mapping.items())
            elif t == 3: edges += [(a, b) for a, bs in st.alternates.items() for b in bs]
            elif t == 2: edges += [(a, b) for a, bs in st.mapping.items() for b in bs]
            elif t == 4: edges += [(lg.Component[0] if lg.Component else a, lg.LigGlyph) for a, lgs in st.ligatures.items() for lg in lgs]
    for _ in range(8):
        ch = 0
        for a, b in edges:
            if b not in grp and a in grp: grp[b] = grp[a]; ch += 1
        if not ch: break
    for n in order: grp.setdefault(n, 'L')
    return grp


def topo(p):
    """(outer contours, holes, smallest hole area) after simplification."""
    q = Path(p); q.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    cs = [(c.clockwise, abs(c.area)) for c in q.contours]
    cs = [c for c in cs if c[1] >= SLIVER]
    if not cs: return (0, 0, 0.0)
    big = max(cs, key=lambda c: c[1])[0]
    outer = sum(1 for c in cs if c[0] == big); holes = [a for d, a in cs if d != big]
    return (outer, len(holes), min(holes) if holes else 0.0)


def topo_ok(before, after):
    if after[0] != before[0] or after[1] != before[1]: return False
    if before[1] and after[2] < MIN_HOLE_RATIO * before[2]: return False
    return True


def net_area(p):
    q = Path(p); q.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    return sum((c.area if c.clockwise else -c.area) for c in q.contours)


def to_glyph(p):
    p.convertConicsToQuads(0.25)
    tp = TTGlyphPen(None); p.draw(Cu2QuPen(tp, 0.5, reverse_direction=False)); g = tp.glyph()
    if g.numberOfContours > 0: g.coordinates.toInt()
    return g


def work(task):
    key, grp, rec = task
    p = Path(); pen = PathPen(p)
    for op, args in rec: getattr(pen, op)(*args)
    k = 1.0 if grp == 'C' else LAT

    def emb(d):
        def once(src):
            s = Path(src); s.stroke(2 * d, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, MITER); s.convertConicsToQuads(0.25)
            return pathops.op(src, s, PathOp.UNION, fix_winding=True, keep_starting_points=False, clockwise=True)
        try: return once(p)
        except pathops.PathOpsError:
            ps = Path(p); ps.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
            try: return once(ps)
            except pathops.PathOpsError: return None

    a0 = net_area(p)
    e0 = emb(TOUCH * k) if TOUCH else None
    before = topo(e0) if e0 is not None else topo(p)
    for d in LADDER:
        e = emb(d * k)
        if e is None: continue
        g = to_glyph(e)
        rr = RecordingPen(); g.draw(rr, None); q = Path(); rr.replay(PathPen(q))
        after = topo(q)
        if topo_ok(before, after) and not (a0 > 0 and not (a0 * AREA_MIN <= net_area(q) <= a0 * AREA_MAX)):
            return key, d, g, before, after
    return key, 0, None, before, before


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src-dir', required=True, help='noto3-moe release assets')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--variants', default='S,W,plain')
    ap.add_argument('--src-tag', default='noto3-moe')
    ap.add_argument('--tag', default='noto3-moe-b3', help='suffix for the output Windows TTF name')
    ap.add_argument('--cache-dir', default=None, help='glyph result cache (default <out-dir>/cache)')
    ap.add_argument('--jobs', type=int, default=os.cpu_count() or 4)
    ap.add_argument('--limit', type=int, default=None, help='test run on the first N glyphs, nothing saved')
    a = ap.parse_args()
    src, out = a.src_dir, a.out_dir
    cdir = a.cache_dir or os.path.join(out, 'cache'); os.makedirs(cdir, exist_ok=True)
    cachef = os.path.join(cdir, 'glyph_cache.pkl')
    cache = pickle.load(open(cachef, 'rb')) if os.path.exists(cachef) and not a.limit else {}
    stats = {}
    for v in a.variants.split(','):
        V = VARIANT_NAMES[v]; t0 = time.time()
        wt = TTFont(os.path.join(src, 'Changzi-%s-CJK-TC-Win-%s.ttf' % (V, a.src_tag)))
        jp = TTCollection(os.path.join(src, 'NotoSansCJK-Regular-%s.ttc' % v)).fonts[0].getBestCmap()
        grp = groups(wt, jp); glyf = wt['glyf']; order = wt.getGlyphOrder()
        if a.limit: order = order[:a.limit]
        keys = {}; tasks = {}
        gs = wt.getGlyphSet()
        for n in order:
            g = glyf[n]
            if g.numberOfContours == 0: continue
            key = (hashlib.md5(g.compile(glyf)).hexdigest(), grp[n]); keys[n] = key
            if key not in cache and key not in tasks:
                rec = DecomposingRecordingPen(gs); gs[n].draw(rec)
                tasks[key] = (key, grp[n], rec.value)
        print(v, 'glyphs', len(keys), 'new tasks', len(tasks), flush=True)
        with Pool(a.jobs) as pool:
            for i, res in enumerate(pool.imap_unordered(work, list(tasks.values()), chunksize=64)):
                cache[res[0]] = res[1:]
                if i % 5000 == 0: print('  ', i, round(time.time() - t0), flush=True)
        if not a.limit: pickle.dump(cache, open(cachef, 'wb'))
        # apply results
        hm = wt['hmtx'].metrics; vm = wt['vmtx'].metrics; newmet = {}
        st = collections.Counter(); fb = collections.defaultdict(list)
        rcmap = {}
        for c, gn in wt.getBestCmap().items(): rcmap.setdefault(gn, c)
        for n, key in keys.items():
            d, g, _, _ = cache[key]; old = glyf[n]
            st[(key[1], d)] += 1
            if d != LADDER[0]: fb[(key[1], d)].append(n)
            if g is None: continue
            oy = old.yMax; glyf.glyphs[n] = g; g.recalcBounds(glyf)
            hm[n] = (hm[n][0], g.xMin); vm[n] = (vm[n][0], vm[n][1] + oy - g.yMax)
            newmet[wt.getGlyphID(n)] = (g, hm[n], vm[n])
        stats[v] = {'counts': {'%s@%s' % k: c for k, c in sorted(st.items())},
                    'fallback_examples': {'%s@%s' % k: [(nm, chr(rcmap[nm]) if nm in rcmap else '') for nm in l[:40]] for k, l in fb.items()}}
        print(v, stats[v]['counts'], flush=True)
        if a.limit: continue
        os.makedirs(out, exist_ok=True)
        wt.save(os.path.join(out, 'Changzi-%s-CJK-TC-Win-%s.ttf' % (V, a.tag)))
        for fam in ('Sans', 'Serif'):
            c = TTCollection(os.path.join(src, 'Noto%sCJK-Regular-%s.ttc' % (fam, v)))
            for f in c.fonts:
                fo = f.getGlyphOrder(); assert len(fo) == len(wt.getGlyphOrder())
                fg = f['glyf']; fh = f['hmtx'].metrics; fv = f['vmtx'].metrics
                for gid, (g, h, vv) in newmet.items(): n = fo[gid]; fg.glyphs[n] = g; fh[n] = h; fv[n] = vv
            os.makedirs(os.path.join(out, v), exist_ok=True)
            c.save(os.path.join(out, v, 'Noto%sCJK-Regular-%s.ttc' % (fam, v)), shareTables=True)
            print('  saved', fam, round(time.time() - t0), flush=True)
        del wt
    json.dump(stats, open(os.path.join(out, 'fallback_stats%s.json' % ('_test' if a.limit else '_' + '_'.join(a.variants.split(',')))), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
