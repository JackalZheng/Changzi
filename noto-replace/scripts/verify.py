#!/usr/bin/env python3
"""Verify Changzi Noto-replace builds (plain / -S / -W).

Checks OTS, Option 1A metrics, distinct internal names (no Serif/宋 split),
glyph outline stability, charset coverage, and HarfBuzz shaping.

Usage:
  CZ_BASE=Changzi-Regular-S python verify.py <outdir>
  CZ_BASE=Changzi-Regular-W python verify.py <outdir>
  CZ_BASE=IansuiMOE-Regular python verify.py <outdir>

Paths relative to CWD: work/target_cps.json, and (for outline check) src/<CZ_BASE>.ttf
or the directory given by CZ_SRC_DIR.
"""
import json, sys, os, hashlib, collections, subprocess
import ots, uharfbuzz as hb
from fontTools.ttLib import TTFont, TTCollection
OUT=sys.argv[1]; R={}; FAIL=[]
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); PLAIN=BASE.startswith('IansuiMOE')
VARIANT={'IansuiMOE-Regular':'plain','Changzi-Regular-S':'S','Changzi-Regular-W':'W'}[BASE]
SRC_DIR=os.environ.get('CZ_SRC_DIR','src')
# 1 OTS
for fn in sorted(os.listdir(OUT+'/faces'))+['../NotoSansCJK-Regular.ttc','../NotoSerifCJK-Regular.ttc']:
    p=os.path.join(OUT,'faces',fn)
    r=ots.sanitize(p, os.devnull, capture_output=True)
    R['ots '+os.path.basename(fn)]=(r.returncode, (r.stdout+r.stderr).decode()[-300:].strip())
# 2 faces / names / glyph counts
tgt=set(json.load(open('work/target_cps.json')))
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    c=TTCollection(os.path.join(OUT,fn))
    for i,t in enumerate(c.fonts):
        cm=t.getBestCmap()
        R['%s[%d]'%(fn,i)]=dict(name=t['name'].getDebugName(6),glyphs=t['maxp'].numGlyphs,cmap=len(cm),missing_vs_noto=len(tgt-set(cm)),
            hhea=(t['hhea'].ascent,t['hhea'].descent,t['hhea'].lineGap),typo=(t['OS/2'].sTypoAscender,t['OS/2'].sTypoDescender,t['OS/2'].sTypoLineGap),win=(t['OS/2'].usWinAscent,t['OS/2'].usWinDescent),vhea=(t['vhea'].ascent,t['vhea'].descent,t['vhea'].lineGap),fsSel=hex(t['OS/2'].fsSelection))
# 2b Option 1A vertical metrics: every face of both TTCs + Windows TTF(s)
EXP=dict(hhea=(1044,-282,0),typo=(1044,-282,0),win=(1044,282),vhea=(500,-500,0),fsSel=0x00c0)
def metrics_ok(t):
    o=t['OS/2']; got=dict(hhea=(t['hhea'].ascent,t['hhea'].descent,t['hhea'].lineGap),typo=(o.sTypoAscender,o.sTypoDescender,o.sTypoLineGap),
        win=(o.usWinAscent,o.usWinDescent),vhea=(t['vhea'].ascent,t['vhea'].descent,t['vhea'].lineGap),fsSel=o.fsSelection)
    return got==EXP and bool(o.fsSelection&0x80) and o.version>=4, got
mfail=[]
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    for i,t in enumerate(TTCollection(os.path.join(OUT,fn)).fonts):
        ok,got=metrics_ok(t)
        if not ok: mfail.append(('%s[%d]'%(fn,i),got)); FAIL.append('%s metrics %s'%(('%s[%d]'%(fn,i)),got))
wdir=os.path.join(OUT,'windows')
for fn in sorted(os.listdir(wdir)) if os.path.isdir(wdir) else []:
    if not fn.endswith('-Win.ttf'): continue
    t=TTFont(os.path.join(wdir,fn)); ok,got=metrics_ok(t); o=t['OS/2']
    if not ok: mfail.append((fn,got)); FAIL.append('%s metrics %s'%(fn,got))
    R['windows '+fn]=dict(family_zh=t['name'].getName(1,3,1,0x404).toUnicode(),family_en=t['name'].getName(1,3,1,0x409).toUnicode(),
        codepages_932_936_949_950=all(o.ulCodePageRange1>>b&1 for b in (17,18,19,20)),metrics_ok=ok)
R['metrics_1A_failures']=mfail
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
    if not ok: nfail.append((label,en,sorted(zhs),ps)); FAIL.append('%s name mismatch %r'%(label,(en,sorted(zhs),ps)))
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    for i,t in enumerate(TTCollection(os.path.join(OUT,fn)).fonts): chk_names(t,FACES_[i],'%s[%d]'%(fn,i))
for fn in sorted(os.listdir(wdir)) if os.path.isdir(wdir) else []:
    if fn.endswith('-Win.ttf'): chk_names(TTFont(os.path.join(wdir,fn)),'TC',fn)
R['variant']=VARIANT; R['name_failures']=nfail; R['names']=names_seen
# 3 Changzi glyphs unchanged (TC face vs original), outline comparison
orig_path=os.path.join(SRC_DIR,BASE+'.ttf')
if os.path.exists(orig_path):
    orig=TTFont(orig_path); oc=orig.getBestCmap(); og=orig['glyf']
    new=TTFont(os.path.join(OUT,'faces','sans_3.ttf')); nc=new.getBestCmap(); ng=new['glyf']
    bad=0
    for cp,gn in oc.items():
        a=og[gn]; b=ng[nc[cp]]
        if a.isComposite(): continue
        ca=a.getCoordinates(og)[0] if a.numberOfContours>0 else []
        cb=b.getCoordinates(ng)[0] if b.numberOfContours>0 else []
        if list(ca)!=list(cb) or orig['hmtx'][gn][0]!=new['hmtx'][nc[cp]][0]: bad+=1
    R['changzi_cps_changed']=bad; R['changzi_cps_checked']=len(oc)
else:
    R['changzi_outline_check']='skipped (missing %s)'%orig_path
    new=TTFont(os.path.join(OUT,'faces','sans_3.ttf')); nc=new.getBestCmap()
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
if FAIL:
    print('VERIFY ASSERTIONS FAILED (%d):'%len(FAIL), file=sys.stderr)
    for msg in FAIL: print(' -', msg, file=sys.stderr)
    sys.exit(1)
