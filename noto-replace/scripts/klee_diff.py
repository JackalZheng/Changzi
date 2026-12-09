import json, collections
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
import os
S='src/'
BASE=os.environ.get('CZ_BASE','Changzi-Regular-S'); WD=os.environ.get('WORKDIR','work'); os.makedirs(WD,exist_ok=True)
cz=TTFont(S+BASE+'.ttf'); czc=cz.getBestCmap(); czg=cz.getGlyphSet()
kl=TTFont(S+'KleeOne-SemiBold.ttf'); klc=kl.getBestCmap(); klg=kl.getGlyphSet()
def jp_range(cp):
    return (0x3000<=cp<=0x30FF or 0x31F0<=cp<=0x31FF or 0x3190<=cp<=0x319F or 0x3200<=cp<=0x33FF or 0x3400<=cp<=0x4DBF or 0x4E00<=cp<=0x9FFF or 0xF900<=cp<=0xFAFF or 0xFF00<=cp<=0xFFEF or 0x20000<=cp<=0x3134F or 0xFE30<=cp<=0xFE4F or 0x2E80<=cp<=0x2FDF)
def pts(gs,gn,s=1.0,adv=None):
    p=DecomposingRecordingPen(gs); gs[gn].draw(p)
    out=[]
    for op,args in p.value:
        for a in args:
            if a is not None: out.append((a[0],a[1]))
    return out
def same(cp):
    a=pts(czg,czc[cp]); b=pts(klg,klc[cp])
    if len(a)!=len(b): return False
    if not a: return True
    # fit: changzi = 1.1*klee + offset
    dx=a[0][0]-1.1*b[0][0]; dy=a[0][1]-1.1*b[0][1]
    return all(abs(x-(1.1*u+dx))<=3 and abs(y-(1.1*v+dy))<=3 for (x,y),(u,v) in zip(a,b))
c=collections.Counter(); diff=[]
for cp in klc:
    if not jp_range(cp): continue
    if cp not in czc: c['klee only']+=1; diff.append(cp); continue
    if same(cp): c['same']+=1
    else: c['diff']+=1; diff.append(cp)
print(c)
blk=collections.Counter()
for cp in diff: blk['%X'%(cp>>8)]+=1
print(sorted(blk.items()))
json.dump(diff,open(WD+'/klee_jp_cps.json','w'))
