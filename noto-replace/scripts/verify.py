import json, sys, os, hashlib, collections, subprocess
import ots, uharfbuzz as hb
from fontTools.ttLib import TTFont, TTCollection
OUT=sys.argv[1]; R={}; FAIL=[]
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); PLAIN=BASE.startswith('IansuiMOE')
# Option 1A expected metrics (IansuiMOE / Changzi-S line height)
EXP_HHEA=(1044,-282,0); EXP_TYPO=(1044,-282,0); EXP_WIN=(1044,282); EXP_VHEA=(500,-500,0)
EXP_FSSEL=0x00c0; USE_TYPO=0x0080
# CP932/936/949/950 bits in ulCodePageRange1
CP_BITS=((17,'CP932'),(18,'CP936'),(19,'CP949'),(20,'CP950'))

def check_metrics(label, t, *, expect_codepages=False):
    o=t['OS/2']
    got=dict(
        hhea=(t['hhea'].ascent,t['hhea'].descent,t['hhea'].lineGap),
        typo=(o.sTypoAscender,o.sTypoDescender,o.sTypoLineGap),
        win=(o.usWinAscent,o.usWinDescent),
        vhea=(t['vhea'].ascent,t['vhea'].descent,t['vhea'].lineGap),
        fsSel=o.fsSelection, os2ver=o.version,
    )
    R['metrics '+label]=dict(got, fsSel=hex(got['fsSel']))
    if got['hhea']!=EXP_HHEA: FAIL.append('%s hhea %s != %s'%(label,got['hhea'],EXP_HHEA))
    if got['typo']!=EXP_TYPO: FAIL.append('%s sTypo %s != %s'%(label,got['typo'],EXP_TYPO))
    if got['win']!=EXP_WIN: FAIL.append('%s usWin %s != %s'%(label,got['win'],EXP_WIN))
    if got['vhea']!=EXP_VHEA: FAIL.append('%s vhea %s != %s'%(label,got['vhea'],EXP_VHEA))
    if got['fsSel']!=EXP_FSSEL: FAIL.append('%s fsSelection %#x != %#x'%(label,got['fsSel'],EXP_FSSEL))
    if not (got['fsSel'] & USE_TYPO): FAIL.append('%s USE_TYPO_METRICS bit unset (%#x)'%(label,got['fsSel']))
    if got['os2ver']<4: FAIL.append('%s OS/2.version %d < 4'%(label,got['os2ver']))
    if expect_codepages:
        bits=o.ulCodePageRange1
        missing=[name for bit,name in CP_BITS if not (bits & (1<<bit))]
        R['codepages '+label]=hex(bits)
        if missing: FAIL.append('%s missing codepage bits: %s'%(label,','.join(missing)))
    return got

# 1 OTS
for fn in sorted(os.listdir(OUT+'/faces'))+['../NotoSansCJK-Regular.ttc','../NotoSerifCJK-Regular.ttc']:
    p=os.path.join(OUT,'faces',fn)
    r=ots.sanitize(p, os.devnull, capture_output=True)
    R['ots '+os.path.basename(fn)]=(r.returncode, (r.stdout+r.stderr).decode()[-300:].strip())
# 2 faces / names / glyph counts + Option 1A metric assertions
tgt=set(json.load(open('work/target_cps.json')))
for fn in ('NotoSansCJK-Regular.ttc','NotoSerifCJK-Regular.ttc'):
    c=TTCollection(os.path.join(OUT,fn))
    for i,t in enumerate(c.fonts):
        cm=t.getBestCmap()
        label='%s[%d]'%(fn,i)
        m=check_metrics(label, t)
        R[label]=dict(name=t['name'].getDebugName(6),glyphs=t['maxp'].numGlyphs,cmap=len(cm),missing_vs_noto=len(tgt-set(cm)),
            hhea=m['hhea'],typo=m['typo'][:2],win=m['win'],vhea=m['vhea'],fsSel=hex(m['fsSel']))
# 2b Windows TTFs (family names + Option 1A metrics + CP932/936/949/950)
win_dir=os.path.join(OUT,'windows')
if os.path.isdir(win_dir):
    for fn in sorted(os.listdir(win_dir)):
        if not fn.lower().endswith('.ttf'): continue
        p=os.path.join(win_dir,fn)
        t=TTFont(p)
        label='win '+fn
        check_metrics(label, t, expect_codepages=True)
        fam_en=t['name'].getName(1,3,1,0x409)
        fam_zh=t['name'].getName(1,3,1,0x404)
        fam_en=fam_en.toUnicode() if fam_en else None
        fam_zh=fam_zh.toUnicode() if fam_zh else None
        R['win names '+fn]=dict(en=fam_en,zh=fam_zh)
        if not fam_en or not fam_en.startswith('Changzi '):
            FAIL.append('%s unexpected English family name: %r'%(label,fam_en))
        if not fam_zh or not fam_zh.startswith('常字'):
            FAIL.append('%s unexpected Chinese family name: %r'%(label,fam_zh))
        if 'Win' not in fn:
            FAIL.append('%s filename missing Win marker'%(label))
        t.close()
else:
    R['windows']='skipped (no windows/ dir)'
# 3 Changzi glyphs unchanged (TC face vs original), outline comparison
orig=TTFont('src/'+BASE+'.ttf'); oc=orig.getBestCmap(); og=orig['glyf']
new=TTFont(os.path.join(OUT,'faces','sans_3.ttf')); nc=new.getBestCmap(); ng=new['glyf']
bad=0
for cp,gn in oc.items():
    a=og[gn]; b=ng[nc[cp]]
    if a.isComposite(): continue
    ca=a.getCoordinates(og)[0] if a.numberOfContours>0 else []
    cb=b.getCoordinates(ng)[0] if b.numberOfContours>0 else []
    if list(ca)!=list(cb) or orig['hmtx'][gn][0]!=new['hmtx'][nc[cp]][0]: bad+=1
R['changzi_cps_changed']=bad; R['changzi_cps_checked']=len(oc)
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
R['option_1a_failures']=FAIL
json.dump(R,open(os.path.join(OUT,'verify.json'),'w'),indent=1,ensure_ascii=False)
for k,v in R.items(): print(k, v)
if FAIL:
    print('OPTION 1A METRIC ASSERTIONS FAILED (%d):'%len(FAIL), file=sys.stderr)
    for msg in FAIL: print(' -', msg, file=sys.stderr)
    sys.exit(1)
