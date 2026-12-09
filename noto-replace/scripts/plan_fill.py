import json, unicodedata, collections
from fontTools.ttLib import TTFont
import os
S='src/'
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); WD=os.environ.get('WORKDIR','work')
os.makedirs(WD,exist_ok=True)
tgt=set(json.load(open('work/target_cps.json')))
cz=TTFont(S+BASE+'.ttf'); czc=cz.getBestCmap()
miss=sorted(tgt-set(czc))
srcs={n:TTFont(S+n+'.ttf').getBestCmap() for n in ['LXGWWenKaiKR-Regular','LXGWWenKaiTC-Regular','LXGWWenKai-Regular','KleeOne-SemiBold','TW-Kai-Ext-B-98_1','NotoSansCJKtc-Regular']}
def hangulish(cp):
    return (0x1100<=cp<=0x11FF or 0x3130<=cp<=0x318F or 0xA960<=cp<=0xA97F or 0xAC00<=cp<=0xD7FF or 0xFFA0<=cp<=0xFFDC or 0x3200<=cp<=0x321E or 0x3260<=cp<=0x327F or cp==0x20A9 or cp==0xFFE6)
def extb(cp): return 0x20000<=cp<=0x2A6DF
def compat(cp): return 0xF900<=cp<=0xFAFF or 0x2F800<=cp<=0x2FA1F
def _gbk():
    r=set(); b5=set()
    for a in range(0x81,0xFF):
        for b in range(0x40,0xFF):
            for enc,tgt in (('gbk',r),('cp950',b5)):
                try:
                    ch=bytes([a,b]).decode(enc)
                    if len(ch)==1 and ord(ch)>=0x3400: tgt.add(ord(ch))
                except Exception: pass
    return r-b5
SIMP=_gbk() if os.environ.get('PREFER_SIMPLIFIED') else set()
assign={}; cnt=collections.Counter(); alias={}
for cp in miss:
    if compat(cp):
        d=unicodedata.normalize('NFD',chr(cp))
        if len(d)==1 and ord(d)!=cp:
            u=ord(d)
            if u in czc: alias[cp]=u; cnt['alias->Changzi']+=1; continue
    order=['LXGWWenKaiKR-Regular','LXGWWenKaiTC-Regular','LXGWWenKai-Regular'] if hangulish(cp) else ['LXGWWenKaiTC-Regular','LXGWWenKai-Regular','LXGWWenKaiKR-Regular','KleeOne-SemiBold']
    if cp in SIMP: order=['LXGWWenKai-Regular']+[o for o in order if o!='LXGWWenKai-Regular']
    if extb(cp): order=order+['TW-Kai-Ext-B-98_1']
    order=order+['NotoSansCJKtc-Regular']
    for n in order:
        if cp in srcs[n]: assign[cp]=n; cnt[n]+=1; break
    else:
        # compat alias to a unified char that will be filled
        d=unicodedata.normalize('NFD',chr(cp))
        if len(d)==1 and ord(d)!=cp: alias[cp]=ord(d); cnt['alias->filled']+=1
        else: cnt['NONE']+=1; print('none %04X'%cp)
print(cnt, 'total miss',len(miss))
# noto leftovers by block
noto=[cp for cp,n in assign.items() if n.startswith('Noto')]
print('noto list', ' '.join('%04X'%c for c in noto[:400]))
json.dump({'assign':{str(k):v for k,v in assign.items()},'alias':{str(k):v for k,v in alias.items()}},open(WD+'/fill_plan.json','w'))
