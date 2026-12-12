#!/usr/bin/env python3
"""Build Changzi drop-in replacements for Android NotoSansCJK-Regular.ttc / NotoSerifCJK-Regular.ttc.

Two variants:
  - 'S' (--variant S): Uses Changzi-Regular-S.ttf as base (simplified codepoints → traditional glyphs)
  - 'plain' (--variant plain): Uses IansuiMOE-Regular.ttf as base (no S-to-T conversion)

Fill priority: Changzi → (JP face) Klee One SemiBold → LXGW WenKai KR (Hangul) → LXGW WenKai TC 
               → LXGW WenKai → LXGW WenKai KR → Klee One → TW-Kai Ext-B (Ext B only) 
               → Noto Sans CJK TC (last resort).

Usage:
  python build_changzi_noto.py --variant S --src-dir ../fonts --out-dir ../output
  python build_changzi_noto.py --variant plain --src-dir ../fonts --out-dir ../output

Required source fonts in --src-dir:
  - Changzi-Regular-S.ttf (for variant=S) or IansuiMOE-Regular.ttf (for variant=plain)
  - KleeOne-SemiBold.ttf, KleeOne-Regular.ttf (optional, for JP face)
  - LXGWWenKai-Regular.ttf, LXGWWenKaiTC-Regular.ttf, LXGWWenKaiKR-Regular.ttf
  - TW-Kai-Ext-B-98_1.ttf (全字庫正楷體)
  - NotoSansCJKtc-Regular.ttf (last resort fill)

Work files (fill_plan.json, target_cps.json) are read from --work-dir (defaults to ./work).
If target_cps.json doesn't exist, you must run plan_fill.py first (or provide it).
"""
import json, sys, os, collections, copy, time, argparse
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.otlLib import builder as otb
from fontTools.ttLib.tables import otTables as ot

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--variant', choices=['S', 'plain'], required=True, 
                       help='S: Changzi-Regular-S base; plain: IansuiMOE-Regular base (no S→T conversion)')
    parser.add_argument('--src-dir', required=True, help='Directory containing source font files')
    parser.add_argument('--work-dir', default='work', help='Work directory for fill_plan.json, etc (default: work)')
    parser.add_argument('--out-dir', required=True, help='Output directory for .ttc files')
    parser.add_argument('--magisk-module', action='store_true', help='Also build Magisk/KernelSU module zip')
    args = parser.parse_args()
    
    SRC_DIR = os.path.abspath(args.src_dir)
    WORK_DIR = os.path.abspath(args.work_dir)
    OUT = os.path.abspath(args.out_dir)
    VARIANT = args.variant
    BASE = 'Changzi-Regular-S' if VARIANT == 'S' else 'IansuiMOE-Regular'
    PLAIN = (VARIANT == 'plain')
    
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK_DIR, exist_ok=True)
    
    T_VORIGIN = 800  # Changzi's constant vertical origin (tsb+yMax)
    t0 = time.time()
    def log(*a): 
        print('[%5.0fs]' % (time.time() - t0), *a, flush=True)
    
    # source transforms: s, src centre-y, dst centre-y
    TF = {
        'KleeOne-SemiBold':     dict(s=1.10, cys=357.25, cyd=393.5),
        'LXGWWenKaiKR-Regular': dict(s=1.10, cys=357.25, cyd=393.5),
        'LXGWWenKaiTC-Regular': dict(s=1.10, cys=357.25, cyd=393.5),
        'LXGWWenKai-Regular':   dict(s=1.10, cys=357.25, cyd=393.5),
        'TW-Kai-Ext-B-98_1':    dict(s=1.20, cys=311.5,  cyd=393.0),
        'NotoSansCJKtc-Regular':dict(s=1.08, cys=380.0,  cyd=393.5),
    }
    SHORT = {
        'KleeOne-SemiBold': 'klee',
        'LXGWWenKaiKR-Regular': 'lxkr',
        'LXGWWenKaiTC-Regular': 'lxtc',
        'LXGWWenKai-Regular': 'lxsc',
        'TW-Kai-Ext-B-98_1': 'twkai',
        'NotoSansCJKtc-Regular': 'noto'
    }
    
    log('Variant:', VARIANT, '| Base:', BASE)
    log('Load base font:', BASE)
    base_path = os.path.join(SRC_DIR, BASE + '.ttf')
    if not os.path.exists(base_path):
        sys.exit(f'ERROR: Base font not found: {base_path}')
    
    f = TTFont(base_path)
    for t in ('FFTM',):
        if t in f: del f[t]
    
    czc = dict(f.getBestCmap())
    order = list(f.getGlyphOrder())
    glyf = f['glyf']
    hmtx = f['hmtx']
    vmtx = f['vmtx']
    for gn in order: 
        glyf[gn]  # force decompile
    
    srcs = {}
    def src(n):
        if n not in srcs:
            p = os.path.join(SRC_DIR, n + '.ttf')
            if not os.path.exists(p):
                log(f'WARNING: Source font not found: {p}')
                return None
            srcs[n] = TTFont(p)
        return srcs[n]
    
    if PLAIN:
        # IansuiMOE vmtx has inconsistent vertical origins (968/1034); normalise to Changzi-S convention (origin top = 800)
        ref_path = os.path.join(SRC_DIR, 'Changzi-Regular-S.ttf')
        if os.path.exists(ref_path):
            ref = TTFont(ref_path)
            rv = ref['vmtx'].metrics
            nfix = 0
            for gn in order:
                if gn in rv: 
                    vmtx.metrics[gn] = rv[gn]
                    nfix += 1
                else:
                    g = glyf[gn]
                    if g.numberOfContours:
                        g.recalcBounds(glyf)
                        vmtx.metrics[gn] = (vmtx.metrics[gn][0], T_VORIGIN - g.yMax)
            log('plain: vmtx normalised from Changzi-S for', nfix, 'glyphs')
        else:
            log('WARNING: Changzi-Regular-S.ttf not found for vmtx normalisation')
    
    added = {}   # (srcname, srcglyph) -> newname
    count = collections.Counter()
    
    def add_glyph(sn, sg):
        key = (sn, sg)
        if key in added: 
            return added[key]
        
        sf = src(sn)
        if sf is None:
            return None
        
        gs = sf.getGlyphSet()
        upm = sf['head'].unitsPerEm
        tf = TF[sn]
        s = tf['s']
        advs = sf['hmtx'][sg][0]
        
        if advs == upm: 
            advd = 1000
        elif advs * 2 == upm: 
            advd = 500
        elif advs == 0: 
            advd = 0
        else: 
            advd = round(advs * s)
        
        rec = DecomposingRecordingPen(gs)
        gs[sg].draw(rec)
        pen = TTGlyphPen(None)
        dx = advd / 2 - s * advs / 2
        dy = tf['cyd'] - s * tf['cys']
        rec.replay(TransformPen(pen, (s, 0, 0, s, dx, dy)))
        g = pen.glyph()
        name = '%s.%s' % (SHORT[sn], sg)
        while name in glyf.glyphs: 
            name += '_'
        
        glyf.glyphs[name] = g
        order.append(name)
        g.recalcBounds(glyf)
        
        if g.numberOfContours == 0:
            hmtx.metrics[name] = (advd, 0)
            vmtx.metrics[name] = (1000, 0)
        else:
            hmtx.metrics[name] = (advd, g.xMin)
            vmtx.metrics[name] = (1000, T_VORIGIN - g.yMax)
        
        added[key] = name
        count[sn] += 1
        return name
    
    # Load fill plan
    plan_path = os.path.join(WORK_DIR, 'fill_plan.json')
    if not os.path.exists(plan_path):
        sys.exit(f'ERROR: fill_plan.json not found at {plan_path}\n'
                 f'Run plan_fill.py first to generate it.')
    
    plan = json.load(open(plan_path))
    assign = {int(k): v for k, v in plan['assign'].items()}
    alias = {int(k): v for k, v in plan['alias'].items()}
    
    base = dict(czc)
    fillsrc = collections.Counter()
    
    log('fill', len(assign), 'codepoints')
    for cp, sn in sorted(assign.items()):
        sf = src(sn)
        if sf is None:
            log(f'WARNING: Skipping cp={hex(cp)}, source {sn} not found')
            continue
        sc = sf.getBestCmap()
        if cp not in sc:
            log(f'WARNING: cp={hex(cp)} not in {sn}')
            continue
        sg = sc[cp]
        gn = add_glyph(sn, sg)
        if gn:
            base[cp] = gn
            fillsrc[sn] += 1
    
    for cp, u in alias.items():
        base[cp] = base[u]
        fillsrc['alias'] += 1
    
    log('fill done', dict(fillsrc), 'glyphs', len(order))
    
    # ---- JP face: Klee One overrides
    kn = 'KleeOne-SemiBold'
    kf = src(kn)
    if kf is None:
        log('WARNING: Klee One not found, skipping JP face customization')
        jp = dict(base)
        jp_cps = []
        imp = set()
    else:
        kc = kf.getBestCmap()
        klee_jp_path = os.path.join(WORK_DIR, 'klee_jp_cps.json')
        if os.path.exists(klee_jp_path):
            jp_cps = json.load(open(klee_jp_path))
        else:
            log('WARNING: klee_jp_cps.json not found, using empty JP override list')
            jp_cps = []
        
        jp = dict(base)
        imp = set(kc.get(cp, None) for cp in jp_cps if cp in kc)
        imp = {g for g in imp if g is not None}
        
        KFEAT_SUB = ['vert', 'vkna', 'hkna', 'ruby', 'hwid', 'fwid', 'pwid']
        KFEAT_POS = ['halt', 'palt', 'vhal', 'vpal']
        
        kg = kf['GSUB'].table
        submaps = {}
        for tag in KFEAT_SUB:
            m = {}
            for fr in kg.FeatureList.FeatureRecord:
                if fr.FeatureTag != tag: 
                    continue
                for li in fr.Feature.LookupListIndex:
                    L = kg.LookupList.Lookup[li]
                    if L.LookupType != 1: 
                        continue
                    for st in L.SubTable: 
                        m.update(st.mapping)
            submaps[tag] = m
        
        changed = True
        while changed:
            changed = False
            for m in submaps.values():
                for a, b in m.items():
                    if a in imp and b not in imp: 
                        imp.add(b)
                        changed = True
        
        for g in sorted(imp, key=kf.getGlyphID): 
            add_glyph(kn, g)
        
        for cp in jp_cps:
            if cp in kc:
                gn = added.get((kn, kc[cp]))
                if gn:
                    jp[cp] = gn
        
        log('klee imported', len(imp), 'JP overrides', len([cp for cp in jp_cps if cp in jp and jp[cp] != base.get(cp)]), 'glyphs', len(order))
    
    if len(order) > 65535: 
        raise SystemExit('too many glyphs %d' % len(order))
    
    f.setGlyphOrder(order)
    glyf.glyphOrder = order
    if hasattr(glyf, '_reverseGlyphOrder'): 
        del glyf._reverseGlyphOrder
    f['maxp'].numGlyphs = len(order)
    
    # ---- OpenType layout
    gmap = f.getReverseGlyphMap(rebuild=True)
    
    def add_lookup_to_feature(table, tag, lookup):
        tl = table.table
        tl.LookupList.Lookup.append(lookup)
        tl.LookupList.LookupCount = len(tl.LookupList.Lookup)
        idx = len(tl.LookupList.Lookup) - 1
        n = 0
        for fr in tl.FeatureList.FeatureRecord:
            if fr.FeatureTag == tag:
                fr.Feature.LookupListIndex.append(idx)
                fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
                n += 1
        return n
    
    if kf and imp:
        for tag, m in submaps.items():
            mm = {added[(kn, a)]: added[(kn, b)] for a, b in m.items() if a in imp and (kn, a) in added and (kn, b) in added}
            if not mm: 
                continue
            L = otb.buildLookup([otb.buildSingleSubstSubtable(mm)])
            n = add_lookup_to_feature(f['GSUB'], tag, L)
            log('GSUB', tag, len(mm), 'feature records', n)
        
        kp = kf['GPOS'].table
        for tag in KFEAT_POS:
            m = {}
            for fr in kp.FeatureList.FeatureRecord:
                if fr.FeatureTag != tag: 
                    continue
                for li in fr.Feature.LookupListIndex:
                    L = kp.LookupList.Lookup[li]
                    if L.LookupType != 1: 
                        continue
                    for st in L.SubTable:
                        gl = st.Coverage.glyphs
                        vals = [st.Value] * len(gl) if st.Format == 1 else st.Value
                        for g, v in zip(gl, vals):
                            if g in imp:
                                d = {}
                                for a in ('XPlacement', 'YPlacement', 'XAdvance', 'YAdvance'):
                                    if hasattr(v, a) and getattr(v, a): 
                                        d[a] = round(getattr(v, a) * 1.1)
                                if d: 
                                    m[added[(kn, g)]] = d
            if m:
                vm = {g: otb.buildValue(d) for g, d in m.items()}
                L = otb.buildLookup(otb.buildSinglePos(vm, gmap))
                n = add_lookup_to_feature(f['GPOS'], tag, L)
                log('GPOS', tag, len(m), 'feature records', n)
    
    # script fix: every script / langsys gets DFLT's features
    for tag in ('GSUB', 'GPOS'):
        tl = f[tag].table
        recs = {sr.ScriptTag: sr for sr in tl.ScriptList.ScriptRecord}
        D = set(recs['DFLT'].Script.DefaultLangSys.FeatureIndex)
        for st in ('hani', 'kana', 'bopo', 'latn', 'hang'):
            if st not in recs:
                sr = ot.ScriptRecord()
                sr.ScriptTag = st
                sr.Script = ot.Script()
                sr.Script.LangSysRecord = []
                sr.Script.LangSysCount = 0
                ls = ot.LangSys()
                ls.LookupOrder = None
                ls.ReqFeatureIndex = 0xFFFF
                ls.FeatureIndex = []
                sr.Script.DefaultLangSys = ls
                tl.ScriptList.ScriptRecord.append(sr)
                recs[st] = sr
        
        for st, sr in recs.items():
            lss = [sr.Script.DefaultLangSys] + [r.LangSys for r in sr.Script.LangSysRecord]
            for ls in lss:
                if ls is None: 
                    continue
                ls.FeatureIndex = sorted(set(ls.FeatureIndex) | D)
                ls.FeatureCount = len(ls.FeatureIndex)
        
        tl.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
        tl.ScriptList.ScriptCount = len(tl.ScriptList.ScriptRecord)
        log(tag, 'scripts', [(sr.ScriptTag, len(sr.Script.DefaultLangSys.FeatureIndex)) for sr in tl.ScriptList.ScriptRecord])
    
    gdef = f['GDEF'].table
    if gdef.GlyphClassDef:
        cd = gdef.GlyphClassDef.classDefs
        kcd = kf['GDEF'].table.GlyphClassDef.classDefs if (kf and kf['GDEF'].table.GlyphClassDef) else {}
        for (sn, sg), nn in added.items():
            if nn not in cd: 
                cd[nn] = kcd.get(sg, 1) if sn == kn else 1
    
    # ---- static tables
    f['post'].formatType = 3.0
    f['post'].extraNames = []
    f['post'].mapping = {}
    
    o = f['OS/2']
    o.usWeightClass = 400
    # Option 1A: REGULAR | USE_TYPO_METRICS (requires OS/2.version >= 4)
    o.fsSelection = 0x00c0
    if o.version < 4:
        o.version = 4
    f['head'].macStyle = 0
    o.ulCodePageRange1 |= (1 << 0) | (1 << 17) | (1 << 18) | (1 << 19) | (1 << 20) | (1 << 21)
    o.recalcUnicodeRanges(f)
    o.recalcAvgCharWidth(f)
    f['head'].fontRevision = 1.011
    
    # Option 1A: unify hhea / sTypo / usWin to IansuiMOE/Changzi-S line height
    # (1044/-282/0 → total 1326) so Android apps that prefer sTypo do not overlap.
    ASC, DESC, WIN_ASC, WIN_DESC = 1044, -282, 1044, 282
    
    def set_metrics(font, kind):
        h = font['hhea']
        h.ascent = ASC
        h.descent = DESC
        h.lineGap = 0
        o = font['OS/2']
        if o.version < 4:
            o.version = 4
        o.fsSelection = 0x00c0  # REGULAR | USE_TYPO_METRICS
        o.sTypoAscender = ASC
        o.sTypoDescender = DESC
        o.sTypoLineGap = 0
        o.usWinAscent = WIN_ASC
        o.usWinDescent = WIN_DESC
        v = font['vhea']
        v.ascent = 500
        v.descent = -500
        v.lineGap = 0
    
    FACES = ['JP', 'KR', 'SC', 'TC', 'HK']
    ZH = {'JP': '日', 'KR': '韓', 'SC': '簡', 'TC': '繁', 'HK': '港'}
    
    variant_label = 'plain (no S→T conversion)' if PLAIN else 'Changzi-S'
    base_label = 'IansuiMOE-Regular' if PLAIN else 'Changzi-S 1.0.1'
    
    COPY = ('Copyright 2025 The Iansui Project Authors (https://github.com/ButTaiwan/iansui); Changzi by 仲佑 鄭. '
            'Copyright 2020 The Klee Project Authors (https://github.com/fontworks-fonts/Klee). '
            'Copyright 2021-2026 The LXGW WenKai Project Authors (https://github.com/lxgw/LxgwWenKai, LxgwWenkaiTC, LxgwWenkaiKR). '
            'Ext-B glyphs: CNS11643 TW-Kai (全字庫正楷體, 國家發展委員會, OGDL-TW 1.0 / OFL 1.1). '
            'A few glyphs: Copyright 2014-2021 Adobe (http://www.adobe.com/), Noto Sans CJK, OFL 1.1.')
    LIC = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
    
    def set_name(font, kind, face):
        fam = 'Changzi CJK %s%s' % ('Serif ' if kind == 'serif' else '', face)
        zh = '常字 CJK %s%s' % ('宋 ' if kind == 'serif' else '', ZH[face])
        ps = 'ChangziCJK%s%s-Regular' % ('Serif' if kind == 'serif' else '', face)
        n = newTable('name')
        n.names = []
        for pid, eid, lid in ((3, 1, 0x409),):
            n.setName(COPY, 0, pid, eid, lid)
            n.setName(fam, 1, pid, eid, lid)
            n.setName('Regular', 2, pid, eid, lid)
            n.setName('1.011;%s' % ps, 3, pid, eid, lid)
            n.setName(fam, 4, pid, eid, lid)
            n.setName('Version 1.011 (%s, Noto drop-in)' % base_label, 5, pid, eid, lid)
            n.setName(ps, 6, pid, eid, lid)
            n.setName('%s with fills from Klee One, LXGW WenKai (TC/SC/KR), TW-Kai Ext-B, Noto Sans CJK; built as Android NotoSansCJK/NotoSerifCJK replacement. Not affiliated with Google/Adobe Noto.' % variant_label, 10, pid, eid, lid)
            n.setName(LIC, 13, pid, eid, lid)
            n.setName('https://openfontlicense.org', 14, pid, eid, lid)
        for lid in (0x404, 0x804, 0xC04, 0x1004, 0x1404, 0x411, 0x412):
            n.setName(zh, 1, 3, 1, lid)
            n.setName('Regular', 2, 3, 1, lid)
            n.setName(zh, 4, 3, 1, lid)
        font['name'] = n
    
    def make_cmap(m):
        c = newTable('cmap')
        c.tableVersion = 0
        c.tables = []
        bmp = {k: v for k, v in m.items() if k < 0x10000}
        for pid, eid, fmt, mm in ((0, 3, 4, bmp), (0, 4, 12, m), (3, 1, 4, bmp), (3, 10, 12, m)):
            st = CmapSubtable.newSubtable(fmt)
            st.platformID = pid
            st.platEncID = eid
            st.language = 0
            st.cmap = dict(mm)
            c.tables.append(st)
        return c
    
    # compile once: save JP face fully, then derive others from it lazily
    os.makedirs(os.path.join(OUT, 'faces'), exist_ok=True)
    set_metrics(f, 'sans')
    set_name(f, 'sans', 'JP')
    f['cmap'] = make_cmap(jp)
    p0 = os.path.join(OUT, 'faces', 'sans_0.ttf')
    log('save', p0)
    f.save(p0)
    log('saved')
    if hasattr(f, 'close'):
        f.close()
    
    stats = {
        'fill_by_source': dict(fillsrc),
        'glyph_added_by_source': {k: v for k, v in count.items()},
        'klee_jp_overrides': len([cp for cp in jp_cps if cp in jp and jp[cp] != base.get(cp)]) if jp_cps else 0,
        'klee_glyphs_imported': len(imp),
        'numGlyphs': len(order),
        'base_cmap': len(base),
        'jp_cmap': len(jp)
    }
    json.dump(stats, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump({'base': {str(k): v for k, v in base.items()}}, open(os.path.join(OUT, 'base_cmap.json'), 'w'))
    
    paths = {'sans': [], 'serif': []}
    for kind in ('sans', 'serif'):
        for i, face in enumerate(FACES):
            t = TTFont(p0, lazy=True)
            set_metrics(t, kind)
            set_name(t, kind, face)
            no = t.getGlyphOrder()
            conv = {nm: no[i] for i, nm in enumerate(order)}
            t['cmap'] = make_cmap({k: conv[v] for k, v in (jp if face == 'JP' else base).items()})
            p = os.path.join(OUT, 'faces', '%s_%d.ttf' % (kind, i))
            if p == p0: 
                p = p0 + '.tmp'
            t.save(p)
            t.close()
            paths[kind].append(p)
        log('faces', kind)
    
    os.replace(p0 + '.tmp', p0)
    paths['sans'][0] = p0
    
    for kind, fn in (('sans', 'NotoSansCJK-Regular.ttc'), ('serif', 'NotoSerifCJK-Regular.ttc')):
        c = TTCollection()
        c.fonts = [TTFont(p, lazy=True) for p in paths[kind]]
        c.save(os.path.join(OUT, fn), shareTables=True)
        log('ttc', fn, os.path.getsize(os.path.join(OUT, fn)))
    
    # Windows single-face TTF
    win_dir = os.path.join(OUT, 'windows')
    script_dir = os.path.dirname(os.path.abspath(__file__))
    make_win_script = os.path.join(script_dir, 'make_windows_ttf.py')
    if os.path.exists(make_win_script):
        import subprocess
        variant_arg = 'plain' if PLAIN else 'S'
        subprocess.check_call([sys.executable, make_win_script, OUT, variant_arg, win_dir])
    else:
        log('WARNING: make_windows_ttf.py not found, skipping Windows TTF generation')
    
    # Magisk module
    if args.magisk_module:
        create_magisk_module(OUT, VARIANT, variant_label)
    
    log('done', stats)

def create_magisk_module(out_dir, variant, variant_label):
    """Create Magisk/KernelSU module zip."""
    import subprocess
    import zipfile
    import datetime
    
    module_id = 'changzi_noto_cjk' if variant == 'S' else 'changzi_noto_cjk_plain'
    module_name = f'Changzi CJK Noto Replace ({variant})'
    version = 'v1.0.1-noto2' + ('' if variant == 'S' else '-plain')
    
    module_dir = os.path.join(out_dir, 'magisk-module')
    os.makedirs(module_dir, exist_ok=True)
    
    # module.prop
    prop_content = f'''id={module_id}
name={module_name}
version={version}
versionCode=10102
author=JackalZheng
description={variant_label} Android Noto CJK replacement. Installs to /system/fonts. Incompatible with other CJK font modules.
'''
    with open(os.path.join(module_dir, 'module.prop'), 'w', encoding='utf-8') as f:
        f.write(prop_content)
    
    # Install script that checks for conflicting modules
    other_id = 'changzi_noto_cjk_plain' if variant == 'S' else 'changzi_noto_cjk'
    install_sh = f'''#!/system/bin/sh
SKIPUNZIP=1
MODULE_DIR="$MODPATH"

# Check for conflicting module
if [ -d "/data/adb/modules/{other_id}" ]; then
    ui_print "ERROR: Conflicting module '{other_id}' is installed"
    ui_print "Please remove it first and reboot before installing this module"
    exit 1
fi

# Create system/fonts directory
mkdir -p "$MODULE_DIR/system/fonts"

# Extract font files
unzip -o "$ZIPFILE" 'system/fonts/*' -d "$MODULE_DIR" >&2

ui_print "Changzi CJK Noto Replace ({variant}) installed"
ui_print "Reboot to apply changes"
'''
    install_path = os.path.join(module_dir, 'customize.sh')
    with open(install_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(install_sh)
    os.chmod(install_path, 0o755)
    
    # Create the zip
    module_fonts_dir = os.path.join(module_dir, 'system', 'fonts')
    os.makedirs(module_fonts_dir, exist_ok=True)
    
    # Copy font files
    for fn in ('NotoSansCJK-Regular.ttc', 'NotoSerifCJK-Regular.ttc'):
        src = os.path.join(out_dir, fn)
        if os.path.exists(src):
            import shutil
            shutil.copy2(src, module_fonts_dir)
    
    # Create zip
    zip_name = f'Changzi-CJK-NotoReplace-module-{version}.zip'
    zip_path = os.path.join(out_dir, zip_name)
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(os.path.join(module_dir, 'module.prop'), 'module.prop')
        zf.write(os.path.join(module_dir, 'customize.sh'), 'customize.sh')
        for fn in os.listdir(module_fonts_dir):
            zf.write(os.path.join(module_fonts_dir, fn), f'system/fonts/{fn}')
    
    print(f'Magisk module created: {zip_path} ({os.path.getsize(zip_path)} bytes)')

if __name__ == '__main__':
    main()
