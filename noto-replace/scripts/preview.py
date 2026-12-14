#!/usr/bin/env python3
"""Render line-height comparison previews for noto3 vs Noto / noto2.

Usage:
  python preview.py \\
    --noto-ttc ref/NotoSansCJK.ttc \\
    --noto2-ttc release-1b/S/NotoSansCJK-Regular-S.ttc \\
    --noto3-ttc release-noto3/S/NotoSansCJK-Regular-S.ttc \\
    --out-dir release-noto3/preview
"""
import argparse
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def hh(path, index):
    t = TTFont(path, fontNumber=index, lazy=True)
    return t['hhea'].ascent / 1000, -t['hhea'].descent / 1000


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--noto-ttc', default=os.path.join(ROOT, 'ref', 'NotoSansCJK.ttc'))
    p.add_argument('--noto2-ttc', default=os.path.join(ROOT, 'release-1b', 'S', 'NotoSansCJK-Regular-S.ttc'))
    p.add_argument('--noto3-ttc', default=os.path.join(ROOT, 'release-noto3', 'S', 'NotoSansCJK-Regular-S.ttc'))
    p.add_argument('--face-index', type=int, default=3, help='TTC face index (default: 3 = TC)')
    p.add_argument('--out-dir', default=os.path.join(ROOT, 'release-noto3', 'preview'))
    args = p.parse_args()

    out = os.path.abspath(args.out_dir)
    os.makedirs(out, exist_ok=True)
    idx = args.face_index
    fonts = [
        ('Noto Sans CJK TC (Android 原廠)', os.path.abspath(args.noto_ttc), idx),
        ('Changzi-S noto2 (目前版)', os.path.abspath(args.noto2_ttc), idx),
        ('Changzi-S noto3 (新版)', os.path.abspath(args.noto3_ttc), idx),
    ]

    lab = ImageFont.truetype(fonts[0][1], 20, index=idx)
    t1 = '歡迎。這裡有海量的電影、節目和人物，快來探索發現吧！'
    t2 = '鬱鬱蔥蔥 永遠 中國 Hello 123 知乎 推薦'

    def render(lh_em, size=36, fname='lh'):
        line = round(size * lh_em)
        width = size * 27 + 40
        nl = 4
        blockh = line * nl + 50
        img = Image.new('RGB', (width, blockh * 3 + 10), 'white')
        d = ImageDraw.Draw(img)
        for k, (label, path, i) in enumerate(fonts):
            f = ImageFont.truetype(path, size, index=i)
            asc, desc = hh(path, i)
            y0 = k * blockh + 5
            d.text(
                (10, y0),
                '%s   行高 %.1fem（固定 %dpx）  hhea %d/-%d'
                % (label, lh_em, line, asc * 1000, desc * 1000),
                font=lab,
                fill=(180, 0, 0),
            )
            top = y0 + 32
            for ln in range(nl):
                text = t1 if ln % 2 == 0 else t2
                lt = top + ln * line
                base = lt + (line - (asc + desc) * size) / 2 + asc * size
                d.rectangle((0, lt, width, lt + line), outline=(205, 225, 255))
                d.text((10, base), text, font=f, fill='black', anchor='ls')
        img.save(os.path.join(out, '%s.png' % fname))
        return img

    render(1.2, fname='compare_lineheight_1.2em')
    render(1.3, fname='compare_lineheight_1.3em')
    render(1.0, fname='compare_lineheight_1.0em_extreme')

    def mask(path, i, ch, px, base, ox, w, h):
        f = ImageFont.truetype(path, px, index=i)
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).text((ox, base), ch, font=f, fill=255, anchor='ls')
        return m

    def edge(m, r=5):
        return ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(r)))

    px = 380
    width = px * 3 + 80
    height = px + 260
    base = int(px * 0.88) + 100
    img = Image.new('RGB', (width, height), 'white')
    d = ImageDraw.Draw(img)
    for e, col in ((880, (255, 170, 170)), (-120, (255, 170, 170)), (0, (170, 170, 170))):
        y = base - e * px / 1000
        d.line((0, y, width, y), fill=col, width=2)
    for index, ch in enumerate('中永國'):
        ox = 20 + index * (px + 20)
        layers = []
        for (label, path, i), col in zip(
            (fonts[0], fonts[1], fonts[2]),
            ((220, 0, 0), (150, 150, 150), (0, 70, 230)),
        ):
            m = edge(mask(path, i, ch, px, base, ox, width, height))
            layers.append((m, col))
        for m, col in layers:
            layer = Image.new('RGB', (width, height), col)
            img.paste(layer, (0, 0), m)
        d.rectangle(
            (ox, base - 880 * px / 1000, ox + px, base + 120 * px / 1000),
            outline=(210, 210, 210),
        )
    caption = ImageFont.truetype(fonts[0][1], 24, index=idx)
    d.text(
        (10, height - 110),
        '紅 = Noto Sans CJK TC   灰 = Changzi-S noto2   藍 = Changzi-S noto3',
        font=caption,
        fill='black',
    )
    d.text(
        (10, height - 70),
        '粉紅線 = 880 / -120（Noto 字身框），灰線 = 基線',
        font=caption,
        fill='black',
    )
    img.save(os.path.join(out, 'overlay_zhong_yong_guo.png'))
    print('wrote previews to', out)


if __name__ == '__main__':
    main()
