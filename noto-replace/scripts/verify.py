#!/usr/bin/env python3
"""Verify Changzi Noto-replace noto3 builds (plain / -S / -W).

Checks OTS, Noto-matching vertical metrics, distinct internal names,
glyph resize vs a noto2 reference build, charset coverage, and HarfBuzz shaping.

Usage:
  CZ_BASE=Changzi-Regular-S python verify.py <outdir>
  CZ_BASE=Changzi-Regular-S python verify.py <outdir> --noto2-out work/out_1c/S --ref-ttc ref/NotoSansCJK.ttc

Paths (overridable):
  --work-dir   target_cps.json (default: work/)
  --noto2-out  noto2 build of the same variant for glyph/cmap compare
  --ref-ttc    Noto Sans CJK TTC for ink median compare
"""
import json, sys, os, hashlib, collections, subprocess, argparse
from fontTools.ttLib import TTFont, TTCollection

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_p=argparse.ArgumentParser(description='Verify noto3 build')
_p.add_argument('outdir')
_p.add_argument('--work-dir', default=os.environ.get('WORKDIR') or os.path.join(ROOT,'work'))
_p.add_argument('--noto2-out', default=None, help='noto2 out dir for same variant (default: work/out_1c/<VARIANT>)')
_p.add_argument('--ref-ttc', default=os.path.join(ROOT,'ref','NotoSansCJK.ttc'))
_args=_p.parse_args()
OUT=_args.outdir; R={}
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); PLAIN=BASE.startswith('IansuiMOE')
VARIANT={'IansuiMOE-Regular':'plain','Changzi-Regular-S':'S','Changzi-Regular-W':'W'}[BASE]
WORK_DIR=os.path.abspath(_args.work_dir)
NOTO2_OUT=os.path.abspath(_args.noto2_out or os.path.join(WORK_DIR,'out_1c',VARIANT))
REF_TTC=os.path.abspath(_args.ref_ttc)
import ots, uharfbuzz as hb  # optional runtime deps (after --help can exit)
# 1 OTS
for fn in sorted(os.listdir(OUT+'/faces'))+['../NotoSansCJK-Regular.ttc','../NotoSerifCJK-Regular.ttc']:
    p=os.path.join(OUT,'faces',fn)
    r=ots.sanitize(p, os.devnull, capture_output=True)
    R['ots '+os.path.basename(fn)]=(r.returncode, (r.stdout+r.stderr).decode()[-300:].strip())
# 2 faces / names / glyph counts
tgt_path=os.path.join(WORK_DIR,'target_cps.json')
if not os.path.exists(tgt_path):
    tgt_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'target_cps.json')
tgt=set(json.load(open(tgt_path)))
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    c=TTCollection(os.path.join(OUT,fn))
    for i,t in enumerate(c.fonts):
        cm=t.getBestCmap()
        R['%s[%d]'%(fn,i)]=dict(name=t['name'].getDebugName(6),glyphs=t['maxp'].numGlyphs,cmap=len(cm),missing_vs_noto=len(tgt-set(cm)),
            hhea=(t['hhea'].ascent,t['hhea'].descent,t['hhea'].lineGap),typo=(t['OS/2'].sTypoAscender,t['OS/2'].sTypoDescender,t['OS/2'].sTypoLineGap),win=(t['OS/2'].usWinAscent,t['OS/2'].usWinDescent),vhea=(t['vhea'].ascent,t['vhea'].descent,t['vhea'].lineGap),fsSel=hex(t['OS/2'].fsSelection))
# 2b noto3: metrics must equal the Noto CJK file replaced (Sans 1160/-288 win 1160/288; Serif 1151/-286 win 1151/286; typo 880/-120/0 both; fsSelection REGULAR only)
EXPK={'sans':dict(hhea=(1160,-288,0),typo=(880,-120,0),win=(1160,288),vhea=(500,-500,0),fsSel=0x0040),
      'serif':dict(hhea=(1151,-286,0),typo=(880,-120,0),win=(1151,286),vhea=(500,-500,0),fsSel=0x0040)}
def metrics_ok(t,kind='sans'):
    o=t['OS/2']; got=dict(hhea=(t['hhea'].ascent,t['hhea'].descent,t['hhea'].lineGap),typo=(o.sTypoAscender,o.sTypoDescender,o.sTypoLineGap),
        win=(o.usWinAscent,o.usWinDescent),vhea=(t['vhea'].ascent,t['vhea'].descent,t['vhea'].lineGap),fsSel=o.fsSelection)
    return got==EXPK[kind], got
mfail=[]
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    for i,t in enumerate(TTCollection(os.path.join(OUT,fn)).fonts):
        ok,got=metrics_ok(t,'sans' if 'Sans' in fn else 'serif')
        if not ok: mfail.append(('%s[%d]'%(fn,i),got))
wdir=os.path.join(OUT,'windows')
for fn in sorted(os.listdir(wdir)) if os.path.isdir(wdir) else []:
    if not fn.endswith('-Win.ttf'): continue
    t=TTFont(os.path.join(wdir,fn)); ok,got=metrics_ok(t); o=t['OS/2']
    if not ok: mfail.append((fn,got))
    R['windows '+fn]=dict(family_zh=t['name'].getName(1,3,1,0x404).toUnicode(),family_en=t['name'].getName(1,3,1,0x409).toUnicode(),
        codepages_932_936_949_950=all(o.ulCodePageRange1>>b&1 for b in (17,18,19,20)),metrics_ok=ok)
R['metrics_noto3_failures']=mfail
# 2c distinct internal names per variant (no Serif/宋 split; sans and serif TTC carry the same names)
NM={'plain':('Changzi Plain CJK','常字 plain CJK','ChangziPlainCJK'),'S':('Changzi-S CJK','常字-S CJK','ChangziSCJK'),'W':('Changzi-W CJK','常字-W CJK','ChangziWCJK')}[VARIANT]
FACES_=['JP','KR','SC','TC','HK']; ZH_={'JP':'日','KR':'韓','SC':'簡','TC':'繁','HK':'港'}
nfail=[]; names_seen={}
def chk_names(t,face,label):
    n=t['name']; en=n.getName(1,3,1,0x409).toUnicode(); ps=n.getName(6,3,1,0x409).toUnicode()
    zhs={n.getName(1,3,1,l).toUnicode() for l in (0x404,0x804,0xC04,0x1004,0x1404,0x411,0x412)}
    exp=('%s %s'%(NM[0],face),'%s %s'%(NM[1],ZH_[face]),'%s%s-Regular'%(NM[2],face))
    full=n.getName(4,3,1,0x409).toUnicode()
    ok=(en,zhs,ps)==(exp[0],{exp[1]},exp[2]) and full==exp[0] and len(en)<=31 and len(exp[1])<=31 and 'Serif' not in en+ps and '宋' not in ''.join(zhs)
    names_seen[label]=(en,sorted(zhs)[0],ps)
    if not ok: nfail.append((label,en,sorted(zhs),ps))
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    for i,t in enumerate(TTCollection(os.path.join(OUT,fn)).fonts): chk_names(t,FACES_[i],'%s[%d]'%(fn,i))
for fn in sorted(os.listdir(wdir)) if os.path.isdir(wdir) else []:
    if fn.endswith('-Win.ttf'): chk_names(TTFont(os.path.join(wdir,fn)),'TC',fn)
R['variant']=VARIANT; R['name_failures']=nfail; R['names']=names_seen
# 3 noto3 glyph checks against noto2 build (same pipeline, only resize differs)
import glob
N2=TTFont(os.path.join(NOTO2_OUT,'faces','sans_3.ttf')); n2g=N2['glyf']; n2c=N2.getBestCmap()
new=TTFont(os.path.join(OUT,'faces','sans_3.ttf')); nc=new.getBestCmap(); ng=new['glyf']
R['glyph_count_noto2_vs_noto3']=(N2['maxp'].numGlyphs,new['maxp'].numGlyphs)
R['glyph_order_identical']=N2.getGlyphOrder()==new.getGlyphOrder()
R['cmap_identical_TC']=n2c==nc
bad_contour=0; nonint=0; adv_changed_C=0; adv_ratio_L=[]; vorg_bad=0; lsb_bad=0; maxover=0; comp=0; ymaxs=[]; ymins=[]
vm=new['vmtx'].metrics; hm=new['hmtx'].metrics
for gn in new.getGlyphOrder():
    a=n2g[gn]; b=ng[gn]
    if b.isComposite(): comp+=1
    if a.numberOfContours!=b.numberOfContours or (a.numberOfContours>0 and len(a.endPtsOfContours)!=len(b.endPtsOfContours)): bad_contour+=1
    if b.numberOfContours>0:
        co=b.getCoordinates(ng)[0]
        if any(isinstance(c[0],float) and c[0]!=int(c[0]) for c in co): nonint+=1
        if vm[gn][1]+b.yMax!=880: vorg_bad+=1
        if hm[gn][1]!=b.xMin: lsb_bad+=1
        ymaxs.append(b.yMax); ymins.append(b.yMin)
    a_adv=N2['hmtx'][gn][0]; b_adv=hm[gn][0]
    if a_adv>=900 and a_adv!=b_adv: adv_changed_C+=1
    if a_adv<900 and a_adv>0: adv_ratio_L.append(b_adv/a_adv)
R.update(contour_mismatch_vs_noto2=bad_contour,noninteger_coords=nonint,composites_left=comp,fullwidth_advance_changed=adv_changed_C,vorigin_not_880=vorg_bad,lsb_not_xmin=lsb_bad)
import statistics as _st
R['latin_advance_ratio_median']=round(_st.median(adv_ratio_L),3)
R['global_ink_extent_yMin_yMax']=(min(ymins),max(ymaxs))
# glyphs sticking out beyond Noto's own envelope (-300..1000) -> report counts
R['glyphs_yMax_gt_1000']=sum(1 for y in ymaxs if y>1000); R['glyphs_yMin_lt_-300']=sum(1 for y in ymins if y<-300)
# all faces: cmap equal to noto2 faces
N2c=TTCollection(os.path.join(NOTO2_OUT,'NotoSansCJK-Regular.ttc')); N3c=TTCollection(os.path.join(OUT,'NotoSansCJK-Regular.ttc'))
R['cmaps_identical_all_5_faces']=[a.getBestCmap()==b.getBestCmap() for a,b in zip(N2c.fonts,N3c.fonts)]
# sample medians vs Noto (Big5 ideographs, TC face)
from fontTools.pens.boundsPen import BoundsPen
def med(path,idx=None):
    f=TTFont(path,fontNumber=idx) if idx is not None else TTFont(path); cm=f.getBestCmap(); gs=f.getGlyphSet(); H=[];W=[];CY=[]
    for hi in range(0xA4,0xC7):
        for lo in list(range(0x40,0x7f))+list(range(0xa1,0xff)):
            try: ch=bytes([hi,lo]).decode('big5')
            except: continue
            g=cm.get(ord(ch))
            if not g: continue
            bp=BoundsPen(gs); gs[g].draw(bp); bb=bp.bounds
            if bb: H.append(bb[3]-bb[1]); W.append(bb[2]-bb[0]); CY.append((bb[3]+bb[1])/2)
    return dict(h=_st.median(H),w=_st.median(W),cy=_st.median(CY))
R['ink_median_Noto_TC']=med(REF_TTC,3); R['ink_median_noto3_TC']=med(os.path.join(OUT,'NotoSansCJK-Regular.ttc'),3); R['ink_median_noto2_TC']=med(os.path.join(NOTO2_OUT,'NotoSansCJK-Regular.ttc'),3)
# 4 charsets
def cs(enc, rng):
    s=set()
    for b in rng:
        try: ch=b.decode(enc)
        except Exception: continue
        if len(ch)==1 and ord(ch)>=0x3400: s.add(ord(ch))
    return s
def two(lo1,hi1,lo2,hi2): return [bytes([a,b]) for a in range(lo1,hi1+1) for b in range(lo2,hi2+1)]
sets={'Big5':cs('cp950',two(0x81,0xFE,0x40,0xFE)),'GBK':cs('gbk',two(0x81,0xFE,0x40,0xFE)),'GB2312':cs('gb2312',two(0xA1,0xF7,0xA1,0xFE)),
      'JIS X 0208':cs('euc_jp',two(0xA1,0xFE,0xA1,0xFE)),'JIS X 0213':cs('euc_jis_2004',two(0xA1,0xFE,0xA1,0xFE)),'KS X 1001':cs('euc_kr',two(0xA1,0xFE,0xA1,0xFE)),'HKSCS':cs('big5hkscs',two(0x81,0xFE,0x40,0xFE))}
for k,s in sets.items(): R['charset '+k]='%d/%d'%(len(s&set(nc)),len(s))
# 5 shaping
def shape(path, idx, text, lang, script=None, direction='ltr', feats=None):
    blob=hb.Blob.from_file_path(path); face=hb.Face(blob,idx); font=hb.Font(face)
    buf=hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); buf.language=lang; buf.direction=direction
    if script: buf.script=script
    hb.shape(font,buf,feats or {})
    return [(face.get_glyph_name(i.codepoint) if False else i.codepoint, p.x_advance,p.y_advance,p.x_offset,p.y_offset) for i,p in zip(buf.glyph_infos,buf.glyph_positions)]
ttc=os.path.join(OUT,'NotoSansCJK-Regular.ttc')
cases=[]
for idx,lang in ((3,'zh-Hant'),(2,'zh-Hans'),(4,'zh-HK'),(0,'ja'),(1,'ko')):
    a=shape(ttc,idx,'台風',lang); b=shape(ttc,idx,'颱風',lang)
    cases.append(('台風→颱風 rule face%d %s (plain expects NO conversion)'%(idx,lang), ([g[0] for g in a]!=[g[0] for g in b]) if PLAIN else ([g[0] for g in a]==[g[0] for g in b])))
    h=shape(ttc,idx,'「漢字」，。',lang); v=shape(ttc,idx,'「漢字」，。',lang,direction='ttb')
    cases.append(('vert on hani text face%d'%idx, [g[0] for g in h]!=[g[0] for g in v]))
    p1=shape(ttc,idx,'「漢」',lang); p2=shape(ttc,idx,'「漢」',lang,feats={'halt':True})
    cases.append(('halt on hani text face%d'%idx, [g[1] for g in p1]!=[g[1] for g in p2]))
    w1=shape(ttc,idx,'ABC',lang,script='Hani'); w2=shape(ttc,idx,'ABC',lang,script='Hani',feats={'fwid':True})
    cases.append(('fwid under hani script face%d'%idx, [g[0] for g in w1]!=[g[0] for g in w2]))
k1=shape(ttc,0,'「かな」',"ja",direction='ttb'); k2=shape(ttc,0,'「かな」',"ja")
cases.append(('JP face kana vert (Klee)', [g[0] for g in k1]!=[g[0] for g in k2]))
R['shaping']=cases
if PLAIN:
    import unicodedata
    ttf=TTCollection(ttc); 
    keep=0; tot=0; conv=[]
    for ch in '们说门头发乱后台风这个简体与万书东买车长问间见热爱现开关马鸟鱼龙':
        cp=ord(ch); tot+=1
        for fi in (2,3):
            cm_=ttf.fonts[fi].getBestCmap()
            if cm_[cp]!=cm_.get(ord(unicodedata.normalize('NFKC',ch)),None) : pass
        # simplified codepoint must NOT share a glyph with its traditional counterpart (checked via base file)
    trad={'们':'們','说':'說','门':'門','头':'頭','风':'風','这':'這','个':'個','简':'簡','体':'體','万':'萬','书':'書','东':'東','买':'買','车':'車','长':'長','问':'問','间':'間','见':'見','热':'熱','爱':'愛','现':'現','开':'開','关':'關','马':'馬','鸟':'鳥','鱼':'魚','龙':'龍'}
    for fi in (0,1,2,3,4):
        cm_=ttf.fonts[fi].getBestCmap()
        same=[s_ for s_,t_ in trad.items() if cm_[ord(s_)]==cm_[ord(t_)]]
        R['plain simplified glyph kept (shares glyph with trad) face%d'%fi]=same
    # 33 GBK simplified gaps filled from LXGW
    import collections
    R['plain unique simplified glyphs']=len(set(cm_[ord(s_)] for s_ in trad))
json.dump(R,open(os.path.join(OUT,'verify.json'),'w'),indent=1,ensure_ascii=False)
for k,v in R.items(): print(k, v)
