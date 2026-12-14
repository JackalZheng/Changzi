#!/usr/bin/env python3
"""Build Changzi (plain / -S / -W) drop-in replacements for Android NotoSansCJK-Regular.ttc / NotoSerifCJK-Regular.ttc (noto3).

noto3 rescales glyphs to match Noto Sans CJK size and copies Noto vertical metrics.
Fill priority: Changzi -> (JP face) Klee One SemiBold -> LXGW WenKai KR (Hangul) -> LXGW WenKai TC -> LXGW WenKai
 -> LXGW WenKai KR -> Klee One -> TW-Kai Ext-B (Ext B only) -> Noto Sans CJK TC (last resort).
Never modifies inputs. Changzi has ONE typeface (Song/Serif style); the Sans and Serif TTC files carry the same design and exist only to replace both Android filenames.
Variant from CZ_BASE: IansuiMOE-Regular=plain, Changzi-Regular-S=S, Changzi-Regular-W=W.

Usage:
  CZ_BASE=Changzi-Regular-S python build_changzi_noto.py --out-dir work/out/S
  python build_changzi_noto.py --out-dir work/out/S --src-dir src --work-dir work --ref-dir ref
"""
import json, sys, os, collections, copy, time, argparse
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.otlLib import builder as otb
from fontTools.ttLib.tables import otTables as ot

SCRIPT_DIR=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(SCRIPT_DIR)

def _parse_args():
    p=argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('outdir', nargs='?', help='Output directory (legacy positional; same as --out-dir)')
    p.add_argument('--out-dir', dest='out_dir', help='Output directory')
    p.add_argument('--src-dir', default=os.environ.get('CZ_SRC_DIR') or os.path.join(ROOT,'src'),
                   help='Source fonts directory (default: <noto-replace>/src or CZ_SRC_DIR)')
    p.add_argument('--work-dir', default=None,
                   help='Work dir for fill_plan.json / klee_jp_cps.json (default: WORKDIR env or <noto-replace>/work)')
    p.add_argument('--ref-dir', default=os.environ.get('CZ_REF_DIR') or os.path.join(ROOT,'ref'),
                   help='Noto reference fonts dir containing NotoSansCJK.ttc (default: <noto-replace>/ref)')
    return p.parse_args()

_args=_parse_args()
OUT=os.path.abspath(_args.out_dir or _args.outdir or os.path.join(ROOT,'work','out'))
S=os.path.abspath(_args.src_dir)+os.sep
WD=os.path.abspath(_args.work_dir or os.path.join(ROOT, os.environ.get('WORKDIR','work')))
REF_DIR=os.path.abspath(_args.ref_dir)
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); PLAIN=BASE.startswith('IansuiMOE')
VARIANT={'IansuiMOE-Regular':'plain','Changzi-Regular-S':'S','Changzi-Regular-W':'W'}[BASE]
os.makedirs(OUT,exist_ok=True)
T_VORIGIN=800          # (pre-resize) Changzi's constant vertical origin; noto3 resize step rewrites vmtx to Noto's origin 880
t0=time.time()
def log(*a): print('[%5.0fs]'%(time.time()-t0),*a,flush=True)

# source transforms: s, src centre-y, dst centre-y
TF={
 'KleeOne-SemiBold':     dict(s=1.10,cys=357.25,cyd=393.5),
 'LXGWWenKaiKR-Regular': dict(s=1.10,cys=357.25,cyd=393.5),
 'LXGWWenKaiTC-Regular': dict(s=1.10,cys=357.25,cyd=393.5),
 'LXGWWenKai-Regular':   dict(s=1.10,cys=357.25,cyd=393.5),
 'TW-Kai-Ext-B-98_1':    dict(s=1.20,cys=311.5, cyd=393.0),
 'NotoSansCJKtc-Regular':dict(s=1.08,cys=380.0, cyd=393.5),
}
SHORT={'KleeOne-SemiBold':'klee','LXGWWenKaiKR-Regular':'lxkr','LXGWWenKaiTC-Regular':'lxtc','LXGWWenKai-Regular':'lxsc','TW-Kai-Ext-B-98_1':'twkai','NotoSansCJKtc-Regular':'noto'}

log('load Changzi')
f=TTFont(S+BASE+'.ttf')
for t in ('FFTM',):
    if t in f: del f[t]
czc=dict(f.getBestCmap())
order=list(f.getGlyphOrder())
glyf=f['glyf']; hmtx=f['hmtx']; vmtx=f['vmtx']
for gn in order: glyf[gn]  # force decompile
srcs={}
def src(n):
    if n not in srcs: srcs[n]=TTFont(S+n+'.ttf')
    return srcs[n]

if PLAIN:
    # IansuiMOE vmtx has inconsistent vertical origins (968/1034); normalise to Changzi-S convention (origin top = 800)
    ref=TTFont(S+'Changzi-Regular-S.ttf'); rv=ref['vmtx'].metrics; nfix=0
    for gn in order:
        if gn in rv: vmtx.metrics[gn]=rv[gn]; nfix+=1
        else:
            g=glyf[gn]
            if g.numberOfContours:
                g.recalcBounds(glyf)
                vmtx.metrics[gn]=(vmtx.metrics[gn][0],T_VORIGIN-g.yMax)
    log('plain: vmtx normalised from Changzi-S for',nfix,'glyphs')
added={}   # (srcname, srcglyph) -> newname
count=collections.Counter()
def add_glyph(sn, sg):
    key=(sn,sg)
    if key in added: return added[key]
    sf=src(sn); gs=sf.getGlyphSet(); upm=sf['head'].unitsPerEm; tf=TF[sn]; s=tf['s']
    advs=sf['hmtx'][sg][0]
    if advs==upm: advd=1000
    elif advs*2==upm: advd=500
    elif advs==0: advd=0
    else: advd=round(advs*s)
    rec=DecomposingRecordingPen(gs); gs[sg].draw(rec)
    pen=TTGlyphPen(None)
    dx=advd/2 - s*advs/2; dy=tf['cyd'] - s*tf['cys']
    rec.replay(TransformPen(pen,(s,0,0,s,dx,dy)))
    g=pen.glyph()
    name='%s.%s'%(SHORT[sn],sg)
    while name in glyf.glyphs: name+='_'
    glyf.glyphs[name]=g; order.append(name)
    g.recalcBounds(glyf)
    if g.numberOfContours==0:
        hmtx.metrics[name]=(advd,0); vmtx.metrics[name]=(1000,0)
    else:
        hmtx.metrics[name]=(advd,g.xMin); vmtx.metrics[name]=(1000,T_VORIGIN-g.yMax)
    added[key]=name; count[sn]+=1
    return name

plan=json.load(open(os.path.join(WD,'fill_plan.json')))
assign={int(k):v for k,v in plan['assign'].items()}
alias={int(k):v for k,v in plan['alias'].items()}
base=dict(czc); fillsrc=collections.Counter()
log('fill',len(assign))
for cp,sn in sorted(assign.items()):
    sg=src(sn).getBestCmap()[cp]
    base[cp]=add_glyph(sn,sg); fillsrc[sn]+=1
for cp,u in alias.items():
    base[cp]=base[u]; fillsrc['alias']+=1
log('fill done',dict(fillsrc),'glyphs',len(order))

# ---- JP face: Klee One overrides
kn='KleeOne-SemiBold'; kf=src(kn); kc=kf.getBestCmap()
jp_cps_path=os.path.join(WD,'klee_jp_cps.json')
if not os.path.exists(jp_cps_path):
    jp_cps_path=os.path.join(SCRIPT_DIR,'klee_jp_cps.json')
jp_cps=json.load(open(jp_cps_path))
jp=dict(base)
imp=set(kc[cp] for cp in jp_cps)
KFEAT_SUB=['vert','vkna','hkna','ruby','hwid','fwid','pwid']
KFEAT_POS=['halt','palt','vhal','vpal']
kg=kf['GSUB'].table
submaps={}
for tag in KFEAT_SUB:
    m={}
    for fr in kg.FeatureList.FeatureRecord:
        if fr.FeatureTag!=tag: continue
        for li in fr.Feature.LookupListIndex:
            L=kg.LookupList.Lookup[li]
            if L.LookupType!=1: continue
            for st in L.SubTable: m.update(st.mapping)
    submaps[tag]=m
changed=True
while changed:
    changed=False
    for m in submaps.values():
        for a,b in m.items():
            if a in imp and b not in imp: imp.add(b); changed=True
for g in sorted(imp, key=kf.getGlyphID): add_glyph(kn,g)
for cp in jp_cps: jp[cp]=added[(kn,kc[cp])]
log('klee imported',len(imp),'JP overrides',len(jp_cps),'glyphs',len(order))
if len(order)>65535: raise SystemExit('too many glyphs %d'%len(order))
f.setGlyphOrder(order); glyf.glyphOrder=order
if hasattr(glyf,'_reverseGlyphOrder'): del glyf._reverseGlyphOrder
f['maxp'].numGlyphs=len(order)

# ---- OpenType layout
gmap=f.getReverseGlyphMap(rebuild=True)
def add_lookup_to_feature(table, tag, lookup):
    tl=table.table; tl.LookupList.Lookup.append(lookup); tl.LookupList.LookupCount=len(tl.LookupList.Lookup)
    idx=len(tl.LookupList.Lookup)-1; n=0
    for fr in tl.FeatureList.FeatureRecord:
        if fr.FeatureTag==tag:
            fr.Feature.LookupListIndex.append(idx); fr.Feature.LookupCount=len(fr.Feature.LookupListIndex); n+=1
    return n
for tag,m in submaps.items():
    mm={added[(kn,a)]:added[(kn,b)] for a,b in m.items() if a in imp}
    if not mm: continue
    L=otb.buildLookup([otb.buildSingleSubstSubtable(mm)])
    n=add_lookup_to_feature(f['GSUB'],tag,L); log('GSUB',tag,len(mm),'feature records',n)
kp=kf['GPOS'].table
for tag in KFEAT_POS:
    m={}
    for fr in kp.FeatureList.FeatureRecord:
        if fr.FeatureTag!=tag: continue
        for li in fr.Feature.LookupListIndex:
            L=kp.LookupList.Lookup[li]
            if L.LookupType!=1: continue
            for st in L.SubTable:
                gl=st.Coverage.glyphs
                vals=[st.Value]*len(gl) if st.Format==1 else st.Value
                for g,v in zip(gl,vals):
                    if g in imp:
                        d={}
                        for a in ('XPlacement','YPlacement','XAdvance','YAdvance'):
                            if hasattr(v,a) and getattr(v,a): d[a]=round(getattr(v,a)*1.1)
                        if d: m[added[(kn,g)]]=d
    if m:
        vm={g:otb.buildValue(d) for g,d in m.items()}
        L=otb.buildLookup(otb.buildSinglePos(vm,gmap))
        n=add_lookup_to_feature(f['GPOS'],tag,L); log('GPOS',tag,len(m),'feature records',n)
# script fix: every script / langsys gets DFLT's features (Changzi only attached vert/hwid/... to DFLT)
for tag in ('GSUB','GPOS'):
    tl=f[tag].table
    recs={sr.ScriptTag:sr for sr in tl.ScriptList.ScriptRecord}
    D=set(recs['DFLT'].Script.DefaultLangSys.FeatureIndex)
    for st in ('hani','kana','bopo','latn','hang'):
        if st not in recs:
            sr=ot.ScriptRecord(); sr.ScriptTag=st; sr.Script=ot.Script(); sr.Script.LangSysRecord=[]; sr.Script.LangSysCount=0
            ls=ot.LangSys(); ls.LookupOrder=None; ls.ReqFeatureIndex=0xFFFF; ls.FeatureIndex=[]
            sr.Script.DefaultLangSys=ls; tl.ScriptList.ScriptRecord.append(sr); recs[st]=sr
    for st,sr in recs.items():
        lss=[sr.Script.DefaultLangSys]+[r.LangSys for r in sr.Script.LangSysRecord]
        for ls in lss:
            if ls is None: continue
            ls.FeatureIndex=sorted(set(ls.FeatureIndex)|D); ls.FeatureCount=len(ls.FeatureIndex)
    tl.ScriptList.ScriptRecord.sort(key=lambda r:r.ScriptTag); tl.ScriptList.ScriptCount=len(tl.ScriptList.ScriptRecord)
    log(tag,'scripts',[(sr.ScriptTag,len(sr.Script.DefaultLangSys.FeatureIndex)) for sr in tl.ScriptList.ScriptRecord])
gdef=f['GDEF'].table
if gdef.GlyphClassDef:
    cd=gdef.GlyphClassDef.classDefs
    kcd=kf['GDEF'].table.GlyphClassDef.classDefs if kf['GDEF'].table.GlyphClassDef else {}
    for (sn,sg),nn in added.items():
        if nn not in cd: cd[nn]=kcd.get(sg,1) if sn==kn else 1


# ======================================================================================================
# noto3: resize every outline to Noto Sans CJK's glyph size / vertical position (keeps Changzi's style)
#  CJK group (full-width, advance>=900, or cp>=U+2E80 / halfwidth forms): x' = S_CJK*(x-adv/2)+adv/2 ; y' = S_CJK*y + DY_CJK ; advance unchanged
#  Latin group (everything else): x' = S_LAT*x ; y' = S_LAT*y + DY_LAT ; advance*S_LAT  (proportional spacing preserved, baseline back on y=0)
# ======================================================================================================
S_CJK=float(os.environ.get('S_CJK','0.905')); DY_CJK=float(os.environ.get('DY_CJK','24'))
S_LAT=float(os.environ.get('S_LAT','0.95'));  DY_LAT=float(os.environ.get('DY_LAT','10'))
NOTO_VORIGIN=880
def noto3_resize():
    gset=f.getGlyphSet(); hm=f['hmtx'].metrics
    revc=collections.defaultdict(set)
    for m in (base,jp):
        for cp,n in m.items(): revc[n].add(cp)
    def cjk_cp(cp): return cp>=0x2E80 and not (0xFB00<=cp<=0xFB4F) or 0xFF61<=cp<=0xFFEF
    grp={}
    for n in order:
        adv=hm[n][0]
        if adv>=900: grp[n]='C'
        elif revc.get(n): grp[n]='C' if any(cjk_cp(c) for c in revc[n]) else 'L'
    # propagate through GSUB (single / alternate / multiple / ligature outputs inherit the input group)
    gs_=f['GSUB'].table; edges=[]
    for L in gs_.LookupList.Lookup:
        for st in L.SubTable:
            if L.LookupType==7: st=st.ExtSubTable
            t=getattr(st,'LookupType',L.LookupType) if L.LookupType==7 else L.LookupType
            if t==1: edges+= list(st.mapping.items())
            elif t==3: edges+=[(a,b) for a,bs in st.alternates.items() for b in bs]
            elif t==2: edges+=[(a,b) for a,bs in st.mapping.items() for b in bs]
            elif t==4: edges+=[(lg.Component[0] if lg.Component else a,lg.LigGlyph) for a,lgs in st.ligatures.items() for lg in lgs]
    for _ in range(6):
        ch=0
        for a,b in edges:
            if b not in grp and a in grp: grp[b]=grp[a]; ch+=1
        if not ch: break
    unres=[n for n in order if n not in grp]
    for n in unres: grp[n]='L'
    log('noto3 groups',collections.Counter(grp.values()),'unresolved->L',len(unres))
    def tf(n):
        if grp[n]=='C':
            a=hm[n][0]; return (S_CJK,0,0,S_CJK,a/2-S_CJK*a/2,DY_CJK)
        return (S_LAT,0,0,S_LAT,0,DY_LAT)
    def tpt(n,x,y):
        a,_,_,d,e,g=tf(n); return a*x+e, d*y+g
    new={}; newadv={}
    for n in order:
        g=glyf[n]
        if g.numberOfContours==0:
            new[n]=None; continue
        rec=DecomposingRecordingPen(gset); gset[n].draw(rec)
        pen=TTGlyphPen(None); rec.replay(TransformPen(pen,tf(n))); ng=pen.glyph()
        if hasattr(ng,'coordinates') and ng.numberOfContours>0: ng.coordinates.toInt()
        ng.program=None if False else ng.program if hasattr(ng,'program') else None
        new[n]=ng
    for n in order:
        ng=new[n]
        if ng is None:
            glyf.glyphs[n]=Glyph(); glyf.glyphs[n].numberOfContours=0
        else: glyf.glyphs[n]=ng
    for n in order:
        g=glyf[n]; a=hm[n][0]
        if grp[n]=='L': a=round(a*S_LAT)
        if g.numberOfContours==0: hm[n]=(a,0)
        else: g.recalcBounds(glyf); hm[n]=(a,g.xMin)
    # vertical metrics: Noto convention = vertical origin y=880, advance height 1000 (unchanged)
    vm=f['vmtx'].metrics
    for n in order:
        g=glyf[n]
        vm[n]=(vm[n][0],0) if g.numberOfContours==0 else (vm[n][0],NOTO_VORIGIN-g.yMax)
    # GPOS: values / anchors follow the glyph transform
    gp=f['GPOS'].table
    def sc_val(v,k):
        if v is None: return
        for at in ('XPlacement','YPlacement','XAdvance','YAdvance'):
            if getattr(v,at,None): setattr(v,at,round(getattr(v,at)*k))
    def anc(a,n):
        if a is None: return
        a.XCoordinate,a.YCoordinate=[round(c) for c in tpt(n,a.XCoordinate,a.YCoordinate)]
    nmix=0
    for L in gp.LookupList.Lookup:
        for st in L.SubTable:
            if L.LookupType==9: st=st.ExtSubTable
            t=L.LookupType if L.LookupType!=9 else st.LookupType
            if t==1:
                gl=st.Coverage.glyphs
                if st.Format==1:
                    gs_set={grp[x] for x in gl}
                    if gs_set=={'L'}: sc_val(st.Value,S_LAT)
                    elif gs_set=={'C'}: pass
                    else: nmix+=1
                else:
                    for x,v in zip(gl,st.Value):
                        if grp[x]=='L': sc_val(v,S_LAT)
            elif t==2 and st.Format==1:
                for x,ps in zip(st.Coverage.glyphs,st.PairSet):
                    for pvr in ps.PairValueRecord:
                        if grp[x]=='L': sc_val(pvr.Value1,S_LAT)
                        if grp[pvr.SecondGlyph]=='L': sc_val(pvr.Value2,S_LAT)
            elif t==4:
                for x,mr in zip(st.MarkCoverage.glyphs,st.MarkArray.MarkRecord): anc(mr.MarkAnchor,x)
                for x,br in zip(st.BaseCoverage.glyphs,st.BaseArray.BaseRecord):
                    for a in br.BaseAnchor: anc(a,x)
            elif t==5:
                for x,mr in zip(st.MarkCoverage.glyphs,st.MarkArray.MarkRecord): anc(mr.MarkAnchor,x)
                for x,lg in zip(st.LigatureCoverage.glyphs,st.LigatureArray.LigatureAttach):
                    for comp in lg.ComponentRecord:
                        for a in comp.LigatureAnchor: anc(a,x)
            elif t==6:
                for x,mr in zip(st.Mark1Coverage.glyphs,st.Mark1Array.MarkRecord): anc(mr.MarkAnchor,x)
                for x,m2 in zip(st.Mark2Coverage.glyphs,st.Mark2Array.Mark2Record):
                    for a in m2.Mark2Anchor: anc(a,x)
            elif t not in (7,8): log('WARN unhandled GPOS lookup type',t)
    if nmix: log('WARN single-pos format1 subtables with mixed groups',nmix)
    lc=f['GDEF'].table.LigCaretList
    if lc:
        for x,lg in zip(lc.Coverage.glyphs,lc.LigGlyph):
            if grp[x]=='L':
                for cv in lg.CaretValue:
                    if cv.Format==1: cv.Coordinate=round(cv.Coordinate*S_LAT)
    json.dump({'S_CJK':S_CJK,'DY_CJK':DY_CJK,'S_LAT':S_LAT,'DY_LAT':DY_LAT,'groups':dict(collections.Counter(grp.values()))},open(os.path.join(OUT,'resize.json'),'w'))
    log('noto3 resize done')
noto3_resize()
# Noto BASE table (identical ideo/romn/icf* values) and vhea
import copy as _copy
_noto=TTFont(os.path.join(REF_DIR,'NotoSansCJK.ttc'),fontNumber=3,lazy=True)
f['BASE']=_copy.deepcopy(_noto['BASE'])

# ---- static tables
f['post'].formatType=3.0; f['post'].extraNames=[]; f['post'].mapping={}
o=f['OS/2']; o.usWeightClass=400; o.fsSelection=0x0040; f['head'].macStyle=0
o.ulCodePageRange1 |= (1<<0)|(1<<17)|(1<<18)|(1<<19)|(1<<20)|(1<<21)
o.recalcUnicodeRanges(f)
o.recalcAvgCharWidth(f)
f['head'].fontRevision=1.013
# noto3 (2026-12-14): metrics identical to the Noto CJK file each output replaces (Sans: 1160/-288, typo 880/-120, win 1160/288;
# Serif: 1151/-286, win 1151/286). Noto does NOT set USE_TYPO_METRICS (fsSelection bit7 off); we keep REGULAR (bit6) only.
METRICS={'sans':dict(asc=1160,desc=-288,winA=1160,winD=288,tA=880,tD=-120),'serif':dict(asc=1151,desc=-286,winA=1151,winD=286,tA=880,tD=-120)}
FS_SELECTION=0x0040   # REGULAR (Noto's own TTC has 0; the Noto TTF has 0x40)
def set_metrics(font,kind):
    m=METRICS[kind]; h=font['hhea']; h.ascent=m['asc']; h.descent=m['desc']; h.lineGap=0
    o=font['OS/2']; o.sTypoAscender=m['tA']; o.sTypoDescender=m['tD']; o.sTypoLineGap=0; o.usWinAscent=m['winA']; o.usWinDescent=m['winD']; o.fsSelection=FS_SELECTION
    o.sxHeight=round(515*S_LAT); o.sCapHeight=round(765*S_LAT); o.yStrikeoutPosition=325; o.yStrikeoutSize=50
    font['post'].underlinePosition=-125; font['post'].underlineThickness=50
    assert o.version>=4
    v=font['vhea']; v.ascent=500; v.descent=-500; v.lineGap=0
FACES=['JP','KR','SC','TC','HK']
ZH={'JP':'日','KR':'韓','SC':'簡','TC':'繁','HK':'港'}
COPY=('Copyright 2025 The Iansui Project Authors (https://github.com/ButTaiwan/iansui); Changzi by 仲佑 鄭. '
      'Copyright 2020 The Klee Project Authors (https://github.com/fontworks-fonts/Klee). '
      'Copyright 2021-2026 The LXGW WenKai Project Authors (https://github.com/lxgw/LxgwWenKai, LxgwWenkaiTC, LxgwWenkaiKR). '
      'Ext-B glyphs: CNS11643 TW-Kai (全字庫正楷體, 國家發展委員會, OGDL-TW 1.0 / OFL 1.1). '
      'A few glyphs: Copyright 2014-2021 Adobe (http://www.adobe.com/), Noto Sans CJK, OFL 1.1.')
LIC='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
VNAMES={'plain':('Changzi Plain CJK','常字 plain CJK','ChangziPlainCJK'),'S':('Changzi-S CJK','常字-S CJK','ChangziSCJK'),'W':('Changzi-W CJK','常字-W CJK','ChangziWCJK')}
VDESC={'plain':'Changzi plain (no simplified-to-traditional conversion)','S':'Changzi-S','W':'Changzi-W'}
VVER={'plain':'IansuiMOE-Regular plain, no S-conversion','S':'Changzi-S 1.0.1','W':'Changzi-W'}
def set_name(font,kind,face):
    # kind (sans/serif) only selects the output filename; Changzi has a single typeface, so names do NOT depend on it
    fe,fz,fp=VNAMES[VARIANT]
    fam='%s %s'%(fe,face); zh='%s %s'%(fz,ZH[face]); ps='%s%s-Regular'%(fp,face)
    assert len(fam)<=31 and len(zh)<=31
    n=newTable('name'); n.names=[]
    for pid,eid,lid in ((3,1,0x409),):
        n.setName(COPY,0,pid,eid,lid); n.setName(fam,1,pid,eid,lid); n.setName('Regular',2,pid,eid,lid)
        n.setName('1.013;%s'%ps,3,pid,eid,lid); n.setName(fam,4,pid,eid,lid); n.setName('Version 1.013 (%s, Noto drop-in, noto3 Noto-size)'%VVER[VARIANT],5,pid,eid,lid)
        n.setName(ps,6,pid,eid,lid); n.setName(VDESC[VARIANT]+' (single typeface, Song/Serif style) with fills from Klee One, LXGW WenKai (TC/SC/KR), TW-Kai Ext-B, Noto Sans CJK; the same font is shipped as both NotoSansCJK-Regular.ttc and NotoSerifCJK-Regular.ttc only to drop-in replace both Android system font filenames. Not affiliated with Google/Adobe Noto.',10,pid,eid,lid)
        n.setName(LIC,13,pid,eid,lid); n.setName('https://openfontlicense.org',14,pid,eid,lid)
    for lid in (0x404,0x804,0xC04,0x1004,0x1404,0x411,0x412):
        n.setName(zh,1,3,1,lid); n.setName('Regular',2,3,1,lid); n.setName(zh,4,3,1,lid)
    font['name']=n
def make_cmap(m):
    c=newTable('cmap'); c.tableVersion=0; c.tables=[]
    bmp={k:v for k,v in m.items() if k<0x10000}
    for pid,eid,fmt,mm in ((0,3,4,bmp),(0,4,12,m),(3,1,4,bmp),(3,10,12,m)):
        st=CmapSubtable.newSubtable(fmt); st.platformID=pid; st.platEncID=eid; st.language=0; st.cmap=dict(mm); c.tables.append(st)
    return c
# compile once: save JP face fully, then derive others from it lazily (shared tables stay byte-identical)
os.makedirs(os.path.join(OUT,'faces'),exist_ok=True)
set_metrics(f,'sans'); set_name(f,'sans','JP'); f['cmap']=make_cmap(jp)
p0=os.path.join(OUT,'faces','sans_0.ttf'); log('save',p0); f.save(p0); log('saved')
f.close() if hasattr(f,'close') else None
stats={'fill_by_source':dict(fillsrc),'glyph_added_by_source':{k:v for k,v in count.items()},'klee_jp_overrides':len(jp_cps),'klee_glyphs_imported':len(imp),'numGlyphs':len(order),'base_cmap':len(base),'jp_cmap':len(jp)}
json.dump(stats,open(os.path.join(OUT,'stats.json'),'w'),indent=1,ensure_ascii=False)
json.dump({'base':{str(k):v for k,v in base.items()}},open(os.path.join(OUT,'base_cmap.json'),'w'))
paths={'sans':[],'serif':[]}
for kind in ('sans','serif'):
    for i,face in enumerate(FACES):
        t=TTFont(p0,lazy=True)
        set_metrics(t,kind); set_name(t,kind,face)
        no=t.getGlyphOrder(); conv={nm:no[i] for i,nm in enumerate(order)}
        t['cmap']=make_cmap({k:conv[v] for k,v in (jp if face=='JP' else base).items()})
        p=os.path.join(OUT,'faces','%s_%d.ttf'%(kind,i))
        if p==p0: p=p0+'.tmp'
        t.save(p); t.close(); paths[kind].append(p)
    log('faces',kind)
os.replace(p0+'.tmp',p0); paths['sans'][0]=p0
for kind,fn in (('sans','NotoSansCJK-Regular.ttc'),('serif','NotoSerifCJK-Regular.ttc')):
    c=TTCollection(); c.fonts=[TTFont(p,lazy=True) for p in paths[kind]]
    c.save(os.path.join(OUT,fn),shareTables=True); log('ttc',fn,os.path.getsize(os.path.join(OUT,fn)))
# Windows single-face TTF + WOFF2: unique face name per variant (see make_windows_ttf.py)
import subprocess; subprocess.check_call([sys.executable,os.path.join(SCRIPT_DIR,'make_windows_ttf.py'),OUT,VARIANT,os.path.join(OUT,'windows')])
log('done',stats)
