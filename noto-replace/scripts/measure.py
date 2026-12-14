#!/usr/bin/env python3
"""Measure vertical metrics + ideograph ink stats. usage: measure.py font [ttc_index]"""
import sys, statistics as st
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.boundsPen import BoundsPen
p=sys.argv[1]; idx=int(sys.argv[2]) if len(sys.argv)>2 else 0
f=TTFont(p,fontNumber=idx,lazy=True) if p.lower().endswith(('.ttc','.otc')) else TTFont(p,lazy=True)
upm=f['head'].unitsPerEm; o=f['OS/2']; h=f['hhea']
print('file',p,idx,'UPM',upm)
print('hhea',h.ascent,h.descent,h.lineGap,'typo',o.sTypoAscender,o.sTypoDescender,o.sTypoLineGap,'win',o.usWinAscent,o.usWinDescent,'fsSel',hex(o.fsSelection),'OS2v',o.version,'xHeight',getattr(o,'sxHeight',None),'cap',getattr(o,'sCapHeight',None))
if 'vhea' in f: v=f['vhea']; print('vhea',v.ascent,v.descent,v.lineGap)
print('VORG' in f and ('VORG default',f['VORG'].defaultVertOriginY) or 'no VORG','vmtx' in f)
if 'BASE' in f:
    b=f['BASE'].table
    for nm in ('HorizAxis','VertAxis'):
        ax=getattr(b,nm)
        if ax:
            print('BASE',nm,[t for t in ax.BaseTagList.BaselineTag] if ax.BaseTagList else None)
            for sr in ax.BaseScriptList.BaseScriptRecord:
                bs=sr.BaseScript.BaseValues
                if bs and sr.BaseScriptTag in('hani','latn','DFLT'): print('  ',sr.BaseScriptTag,[c.Coordinate for c in bs.BaseCoord],getattr(bs,'DefaultIndex',None))
else: print('no BASE')
gs=f.getGlyphSet(); cm=f.getBestCmap()
def bb(ch):
    g=cm.get(ord(ch))
    if g is None: return None
    bp=BoundsPen(gs); gs[g].draw(bp); return bp.bounds, f['hmtx'][g][0]
for ch in '中國永田口一鬱的是Hx':
    r=bb(ch)
    if r: (b,a)=r; print(ch,'bbox',tuple(round(x) for x in b),'adv',a,'h',round(b[3]-b[1]),'w',round(b[2]-b[0]),'cy',round((b[3]+b[1])/2),'cx',round((b[2]+b[0])/2))
cs=[]
for hi in range(0xA4,0xC7):
    for lo in list(range(0x40,0x7f))+list(range(0xa1,0xff)):
        try: cs.append(bytes([hi,lo]).decode('big5'))
        except: pass
H=[];W=[];CY=[];CX=[];YMIN=[];YMAX=[]
for ch in cs:
    r=bb(ch)
    if not r or not r[0]: continue
    b=r[0]; H.append(b[3]-b[1]);W.append(b[2]-b[0]);CY.append((b[3]+b[1])/2);CX.append((b[2]+b[0])/2);YMIN.append(b[1]);YMAX.append(b[3])
n=len(H); m=st.median
print('N',n,'UPM-norm(per 1000) median h %.1f w %.1f cy %.1f cx %.1f ymin %.1f ymax %.1f'%tuple(m(x)*1000/upm for x in (H,W,CY,CX,YMIN,YMAX)),'mean h %.1f w %.1f cy %.1f'%tuple(st.mean(x)*1000/upm for x in (H,W,CY)))
q=lambda x,p: sorted(x)[int(len(x)*p)]*1000/upm
print('h p10/p90 %.0f/%.0f w p10/p90 %.0f/%.0f'%(q(H,.1),q(H,.9),q(W,.1),q(W,.9)))
