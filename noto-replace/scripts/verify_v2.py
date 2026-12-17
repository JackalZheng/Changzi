#!/usr/bin/env python3
"""verify_v2.py — check an emboldened font against the noto3-moe reference (one file per process).

Checks: advances unchanged, vertical origin preserved, lsb == xMin, cmap identical, shaping of
sample strings identical to noto3-moe, S->T phrase rules (S/W, not on the JP face), curly quotes
separate with advance 1000, JP face keeps 面会, no other table changed (GSUB compared
semantically), hhea/vhea only extents changed, TTC faces share the Windows TTF glyf,
woff2 outlines match the TTF; optional OTS sanitize.

usage:
  python verify_v2.py FONT VARIANT --ref-dir moe_release [--ref-tag noto3-moe]
                      [--win-ttf Changzi-S-CJK-TC-Win-v2.0.0.ttf] [--json out.json] [--ots]
  VARIANT = S | W | plain
requires: fonttools, uharfbuzz (ots-python for --ots)
"""
import argparse, io, os, sys, json, gc, tempfile
import uharfbuzz as hb
from fontTools.ttLib import TTFont, woff2
from fontTools.misc.xmlWriter import XMLWriter

CHANGED = {'glyf', 'loca', 'hmtx', 'vmtx', 'maxp', 'head', 'name'}
TESTS = [('后面', '後面'), ('柜台', '櫃檯'), ('台风', '颱風'), ('桥梁', '橋樑'), ('举荐征辟', '舉薦征辟'),
         ('一目了然', '一目瞭然'), ('了解', '了解'), ('软件', '軟件')]
SAMPLES = [s for s, _ in TESTS] + ['軟件', '面会', '会社', '台湾', '‘a’“b”', '「書」『名』', "It's", '賈永婕曝薰']
EXT = {'minLeftSideBearing', 'minRightSideBearing', 'xMaxExtent', 'minTopSideBearing', 'minBottomSideBearing', 'yMaxExtent'}


def shaper(p, idx):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(p), idx))
    def sh(s):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(font, b, {})
        return [i.codepoint for i in b.glyph_infos], [x.x_advance for x in b.glyph_positions]
    return sh


def raw(f, t): return f.reader[t] if t in f.reader else None


def same_table(nf, of, t):
    if raw(nf, t) == raw(of, t): return True
    if t != 'GSUB': return False
    def x(f):
        s = io.StringIO(); f[t].toXML(XMLWriter(s), f); return s.getvalue()
    return x(nf) == x(of)   # fontTools may repack GSUB with identical content


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('font'); ap.add_argument('variant', choices=['S', 'W', 'plain'])
    ap.add_argument('--ref-dir', required=True); ap.add_argument('--ref-tag', default='noto3-moe')
    ap.add_argument('--win-ttf', default=None, help='Windows TTF of the same build (for TTC/woff2 cross-checks)')
    ap.add_argument('--json', default=None); ap.add_argument('--ots', action='store_true')
    a = ap.parse_args()
    path, v = a.font, a.variant; V = {'S': 'S', 'W': 'W', 'plain': 'Plain'}[v]
    name = os.path.basename(path); tmp = None
    if path.endswith('.woff2'):
        fd, tmp = tempfile.mkstemp(suffix='.ttf'); os.close(fd); woff2.decompress(path, tmp); real = tmp; kind = 'woff2'
    else:
        real = path; kind = 'ttc' if path.endswith('.ttc') else 'ttf'
    if kind == 'ttc':
        fam = 'Sans' if 'Sans' in name else 'Serif'
        old = os.path.join(a.ref_dir, 'Noto%sCJK-Regular-%s.ttc' % (fam, v)); nfaces = 5
    else:
        old = os.path.join(a.ref_dir, 'Changzi-%s-CJK-TC-Win-%s.ttf' % (V, a.ref_tag)); nfaces = 1
    res = {'file': name, 'faces': {}}; ok_all = True
    for i in range(nfaces):
        nf = TTFont(real, fontNumber=i, lazy=True) if kind == 'ttc' else TTFont(real, lazy=True)
        of = TTFont(old, fontNumber=i, lazy=True) if kind == 'ttc' else TTFont(old, lazy=True)
        r = {}
        if kind != 'woff2':
            r['other_tables_changed'] = [t for t in sorted(set(of.reader.keys()) | set(nf.reader.keys()))
                                         if t not in CHANGED and t not in ('hhea', 'vhea') and not same_table(nf, of, t)] or 'none'
            hv = []
            for t in ('hhea', 'vhea'):
                hv += [t + '.' + k for k in vars(nf[t]) if k != 'tableTag' and getattr(nf[t], k) != getattr(of[t], k) and k not in EXT]
            r['hhea_vhea_non_extent_changed'] = hv or 'none'
        nh, oh = nf['hmtx'].metrics, of['hmtx'].metrics; nv, ov = nf['vmtx'].metrics, of['vmtx'].metrics
        r['adv_h_changed'] = sum(1 for n, (adv, _) in oh.items() if nh[n][0] != adv)
        r['adv_v_changed'] = sum(1 for n, (adv, _) in ov.items() if nv[n][0] != adv)
        ng, og = nf['glyf'], of['glyf']; vo = ls = cnt = 0
        for n in nf.getGlyphOrder()[::7]:
            g1, g0 = ng[n], og[n]
            if g1.numberOfContours <= 0 or g0.numberOfContours <= 0: continue
            g1.recalcBounds(ng); g0.recalcBounds(og); cnt += 1
            if nv[n][1] + g1.yMax != ov[n][1] + g0.yMax: vo += 1
            if nh[n][1] != g1.xMin: ls += 1
        r.update(sampled=cnt, vorigin_changed=vo, lsb_mismatch=ls)
        cm = {c: nf.getGlyphID(g) for c, g in nf.getBestCmap().items()}
        ocm = {c: of.getGlyphID(g) for c, g in of.getBestCmap().items()}
        r['cmap_same'] = cm == ocm
        ns = shaper(real, i); os_ = shaper(old, i)
        r['same_as_ref'] = all(ns(s) == os_(s) for s in SAMPLES)
        jp = (kind == 'ttc' and i == 0)
        if v in ('S', 'W') and not jp: r['phrases'] = [s for s, e in TESTS if ns(s)[0] != [cm[ord(c)] for c in e]] or 'ok'
        else: r['no_conversion'] = [s for s, e in TESTS if ns(s)[0] != [cm[ord(c)] for c in s]] or 'ok'
        if jp: r['JP_面会_unchanged'] = ns('面会')[0] == [cm[ord('面')], cm[ord('会')]]
        q = [cm[c] for c in (0x2018, 0x2019, 0x201C, 0x201D)]; br = [cm[c] for c in (0x300C, 0x300D, 0x300E, 0x300F)]
        r['quotes_separate_adv1000'] = len(set(q)) == 4 and not set(q) & set(br) and ns('‘’“”')[1] == [1000] * 4
        ph = r.get('phrases', r.get('no_conversion')) == 'ok'
        ok = (r['adv_h_changed'] == 0 and r['adv_v_changed'] == 0 and r['vorigin_changed'] == 0 and r['lsb_mismatch'] == 0
              and r['cmap_same'] and r['same_as_ref'] and ph and r['quotes_separate_adv1000'] and r.get('JP_面会_unchanged', True)
              and r.get('other_tables_changed', 'none') == 'none' and r.get('hhea_vhea_non_extent_changed', 'none') == 'none')
        r['ok'] = ok; ok_all &= ok; res['faces'][i] = r
        nf.close(); of.close(); gc.collect()
    if a.win_ttf and kind == 'ttc':
        wg = TTFont(a.win_ttf, lazy=True).reader['glyf']
        res['glyf_equals_win_ttf'] = all(TTFont(real, fontNumber=i, lazy=True).reader['glyf'] == wg for i in range(5))
        ok_all &= res['glyf_equals_win_ttf']
    if a.win_ttf and kind == 'woff2':
        t = TTFont(real, lazy=True); w = TTFont(a.win_ttf, lazy=True)
        same = all(t['glyf'][n].getCoordinates(t['glyf'])[0] == w['glyf'][n].getCoordinates(w['glyf'])[0]
                   for n in w.getGlyphOrder()[::41] if w['glyf'][n].numberOfContours > 0)
        res['outlines_match_ttf_sample'] = same; ok_all &= same
    if a.ots:
        import ots
        o = ots.sanitize(path, os.devnull, capture_output=True); res['ots_rc'] = o.returncode; ok_all &= o.returncode == 0
    res['ok'] = ok_all
    if a.json: json.dump(res, open(a.json, 'w'), ensure_ascii=False, indent=1)
    if tmp: os.remove(tmp)
    print(name, 'PASS' if ok_all else 'FAIL', '' if ok_all else json.dumps(res, ensure_ascii=False))
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
