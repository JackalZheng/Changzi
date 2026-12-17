#!/usr/bin/env python3
"""preview_weight.py — side-by-side weight comparison image (headline + body, regular and synthetic bold).

usage:
  python preview_weight.py --out compare.png \
      --font "Noto Sans CJK TC（參考）=/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc#3" \
      --font "noto3-moe（未加粗）=moe_release/Changzi-S-CJK-TC-Win-noto3-moe.ttf" \
      --font "v2.0.0（+3）=release_v2/Changzi-S-CJK-TC-Win-v2.0.0.ttf" [--label-font PATH#INDEX]
Each --font is LABEL=PATH[#TTC_INDEX]. Requires Pillow built with libraqm.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, features

COLORS = [(70, 70, 70), (150, 90, 30), (30, 90, 160), (30, 120, 70), (120, 40, 120), (160, 50, 50)]
TL = ['賈永婕成首位台北101明星董座', '「學經歷曝」 歷任最美曾是她']
BL = ['賈永婕、陳敏薰先後成為台北101董事長，', '兩人都有姣好的外貌。（圖／賈永婕', '臉書、中時資料照）']
META = '08:19 2024/08/23 中時新聞網 蕭雅文 以行動力挺'


def parse(spec):
    label, p = spec.split('=', 1)
    path, _, idx = p.partition('#')
    return label, path, int(idx or 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--font', action='append', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--label-font', default=None, help='font for the colored labels (default: first --font)')
    ap.add_argument('--width', type=int, default=1080)
    a = ap.parse_args()
    assert features.check('raqm'), 'Pillow needs libraqm for CJK shaping'
    fonts = [parse(s) for s in a.font]
    lp, _, li = (a.label_font or '%s#%d' % fonts[0][1:]).partition('#'); li = int(li or 0)
    def font(p, i, sz): return ImageFont.truetype(p, sz, index=i, layout_engine=ImageFont.Layout.RAQM)
    W = a.width; pad = 30; im = Image.new('RGB', (W, len(fonts) * 1000), 'white'); d = ImageDraw.Draw(im)
    lab = font(lp, li, 40); tags = font(lp, li, 26); y = 0
    for k, (label, p, i) in enumerate(fonts):
        d.rectangle([0, y, W, y + 64], fill=COLORS[k % len(COLORS)]); d.text((pad, y + 48), label, font=lab, fill='white', anchor='ls'); y += 64
        ft = font(p, i, 68); fb = font(p, i, 44); fm = font(p, i, 36)
        def para(lines, f, lh, bold, tag):
            nonlocal y
            if tag: d.text((pad, y + 30), tag, font=tags, fill=(140, 140, 140), anchor='ls')
            y += 34
            for ln in lines:
                y += lh
                d.text((pad, y - int(lh * 0.22)), ln, font=f, fill=(20, 20, 20), anchor='ls', language='zh-TW', stroke_width=bold, stroke_fill=(20, 20, 20))
            y += 14
        para(TL, ft, 96, 0, '標題 68px 常規'); para(TL, ft, 96, 1.05, '標題 68px 合成粗體（約 Android fake bold：size/32）')
        para(BL, fb, 66, 0, '內文 44px'); para([META], fm, 54, 0, ''); y += 24
    im.crop((0, 0, W, y)).save(a.out); print(a.out, (W, y))


if __name__ == '__main__':
    main()
