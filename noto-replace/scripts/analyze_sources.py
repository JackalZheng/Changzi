import json, statistics, sys
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
S='src/'
def cm(f): return f.getBestCmap()
cz=TTFont(S+'Changzi-Regular-S.ttf'); czc=cm(cz)
tgt=set()
for fn in ['phone/NotoSansCJK-Regular.ttc','phone/NotoSerifCJK-Regular.ttc']:
    c=TTCollection(fn,lazy=True)
    for i,t in enumerate(c.fonts):
        s=set(t.getBestCmap()); print(fn,i,len(s)); tgt|=s
print('target union',len(tgt),'changzi',len(czc),'missing',len(tgt-set(czc)))
json.dump(sorted(tgt),open('work/target_cps.json','w'))
def metrics(f, cps):
    gs=f.getGlyphSet(); c=cm(f); upm=f['head'].unitsPerEm
    out={}
    for cp in cps:
        g=c.get(cp)
        if not g: continue
        bp=BoundsPen(gs); gs[g].draw(bp)
        if not bp.bounds: continue
        ap=AreaPen(gs); gs[g].draw(ap)
        x0,y0,x1,y1=[v*1000/upm for v in bp.bounds]
        out[cp]=(x1-x0,y1-y0,(y0+y1)/2,(x0+x1)/2,abs(ap.value)*(1000/upm)**2)
    return out
import random
random.seed(1)
common=[cp for cp in range(0x4E00,0x9FA6) if cp in czc]
sample=random.sample(common,1500)
czm=metrics(cz,sample)
names=['KleeOne-SemiBold','KleeOne-Regular','LXGWWenKai-Medium','LXGWWenKai-Regular','LXGWWenKaiTC-Medium','LXGWWenKaiTC-Regular','LXGWWenKaiKR-Medium','LXGWWenKaiKR-Regular','TW-Kai-Ext-B-98_1','NotoSansCJKtc-Regular']
res={}
for n in names:
    f=TTFont(S+n+'.ttf'); c=cm(f)
    print('\n==',n,'upm',f['head'].unitsPerEm,'glyphs',f['maxp'].numGlyphs,'cmap',len(c),'wt',f['OS/2'].usWeightClass, 'covers missing',len((tgt-set(czc))&set(c)))
    m=metrics(f,sample)
    k=[cp for cp in sample if cp in m and cp in czm]
    if len(k)<50: 
        # ext B: compare TW-Kai via its own? skip
        print(' too few common',len(k)); continue
    h=statistics.median(czm[cp][1]/m[cp][1] for cp in k)
    w=statistics.median(czm[cp][0]/m[cp][0] for cp in k)
    cy=statistics.median(m[cp][2] for cp in k); cx=statistics.median(m[cp][3] for cp in k)
    # ink density ratio normalized by bbox^2 (weight proxy): area / (scaled)
    a=statistics.median(czm[cp][4]/(m[cp][4]*h*w) for cp in k)
    print(' n',len(k),'scale h %.3f w %.3f'%(h,w),'src cy %.1f cx %.1f'%(cy,cx),'changzi ink / scaled src ink %.3f'%a)
    res[n]=dict(h=h,w=w,cy=cy,cx=cx,ink=a)
print('changzi cy',statistics.median(czm[cp][2] for cp in czm),'cx',statistics.median(czm[cp][3] for cp in czm))
json.dump(res,open('work/scale.json','w'),indent=1)
