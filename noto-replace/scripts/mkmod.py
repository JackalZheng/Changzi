#!/usr/bin/env python3
"""Package Magisk/KernelSU modules and release assets for noto3 builds.

Reads per-variant build outputs (NotoSans/Serif TTC + windows/*.ttf) and writes
module zips + renamed release files. Generates WOFF2 siblings for Windows TTFs.

Usage (from noto-replace/):
  python scripts/mkmod.py \\
    --build-root work/out_3 \\
    --module-template work/module_1a \\
    --release-dir release-noto3

Expected layout under --build-root: S/, W/, plain/ each with Noto*.ttc and windows/.
--module-template needs META-INF/, licenses/, and customize.sh (tail reused).
"""
import argparse
import os
import shutil
import zipfile

from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--build-root', default=os.path.join(ROOT, 'work', 'out_3'),
                   help='Directory containing S/ W/ plain/ build outputs')
    p.add_argument('--module-template', default=os.path.join(ROOT, 'work', 'module_1a'),
                   help='Template module dir with META-INF, licenses, customize.sh')
    p.add_argument('--release-dir', default=os.path.join(ROOT, 'release-noto3'),
                   help='Output directory for release assets')
    p.add_argument('--work-mod-dir', default=os.path.join(ROOT, 'work', 'mod_3'),
                   help='Scratch dir for assembled modules')
    args = p.parse_args()

    build_root = os.path.abspath(args.build_root)
    tmpl = os.path.abspath(args.module_template)
    release_dir = os.path.abspath(args.release_dir)
    mod_root = os.path.abspath(args.work_mod_dir)

    shutil.rmtree(mod_root, ignore_errors=True)
    os.makedirs(release_dir, exist_ok=True)

    module_id = {
        'S': 'changzi_noto_cjk',
        'W': 'changzi_noto_cjk_w',
        'plain': 'changzi_noto_cjk_plain',
    }
    zip_name = {
        'S': 'Changzi-CJK-NotoReplace-module-v1.0.1-noto3.zip',
        'W': 'Changzi-CJK-NotoReplace-module-W-v1.0.1-noto3.zip',
        'plain': 'Changzi-CJK-NotoReplace-module-plain-v1.0.1-noto3.zip',
    }
    name = {
        'S': '常字-S CJK（取代系統 Noto CJK 字型檔）',
        'W': '常字-W CJK（取代系統 Noto CJK 字型檔）',
        'plain': '常字 plain CJK（取代系統 Noto CJK 字型檔，不簡轉繁）',
    }
    ver = {
        'S': '1.0.1-noto3',
        'W': '1.0.1-noto3-W',
        'plain': '1.0.1-noto3-plain',
    }
    label = {'S': '常字-S', 'W': '常字-W', 'plain': '常字 plain'}
    extra = {
        'S': '',
        'W': '',
        'plain': ' no S-to-T conversion, simplified glyphs kept;',
    }
    short = {'S': '-S', 'W': '-W', 'plain': 'plain'}

    customize_path = os.path.join(tmpl, 'customize.sh')
    tail = open(customize_path, encoding='utf8').read()
    tail = tail[tail.index('for f in NotoSansCJK'):]

    for v in ('S', 'W', 'plain'):
        others = [o for o in ('S', 'W', 'plain') if o != v]
        module_dir = os.path.join(mod_root, v)
        os.makedirs(os.path.join(module_dir, 'system', 'fonts'), exist_ok=True)
        shutil.copytree(os.path.join(tmpl, 'META-INF'), os.path.join(module_dir, 'META-INF'))
        shutil.copytree(os.path.join(tmpl, 'licenses'), os.path.join(module_dir, 'licenses'))
        for fn in ('NotoSansCJK-Regular.ttc', 'NotoSerifCJK-Regular.ttc'):
            shutil.copy(
                os.path.join(build_root, v, fn),
                os.path.join(module_dir, 'system', 'fonts', fn),
            )
        desc = (
            'Systemless replace /system/fonts/NotoSansCJK-Regular.ttc and '
            'NotoSerifCJK-Regular.ttc with the single Changzi %s typeface '
            '(Song/Serif style; both Android filenames get the same font, '
            'there is no separate Sans design;%s JP=Klee One, KR Hangul=LXGW WenKai KR). '
            'Glyphs rescaled to Noto Sans CJK size and vertical metrics identical to Noto (noto3). '
            'fonts.xml untouched. Mutually exclusive with the %s modules. '
            'Remove module + reboot to roll back.'
        ) % (
            short[v],
            extra[v],
            ' and '.join(short[o] for o in others),
        )
        prop = (
            f'id={module_id[v]}\n'
            f'name={name[v]}\n'
            f'version={ver[v]}\n'
            f'versionCode=10103\n'
            f'author=JackalZH (Changzi) / build 2026-12-14 (noto3: Noto size + metrics)\n'
            f'description={desc}\n'
        )
        open(os.path.join(module_dir, 'module.prop'), 'w', encoding='utf8').write(prop)

        customize = '# Changzi CJK Noto drop-in - install checks (no fonts.xml changes)\n'
        customize += (
            f'ui_print "- {label[v]}：以同一套常字（單一字體）取代 '
            f'NotoSansCJK / NotoSerifCJK 兩個系統檔名（noto3：字形大小與行高比照 Noto）"\n'
        )
        customize += '# mutual exclusion among the three variants (plain / -S / -W)\n'
        for o in others:
            customize += (
                f'if [ -d "/data/adb/modules/{module_id[o]}" ] && '
                f'[ ! -f "/data/adb/modules/{module_id[o]}/remove" ]; then\n'
                f'  abort "! 已安裝「{label[o]} 版」({module_id[o]})，'
                f'請先移除該模組並重開機，再安裝本模組（三個版本互斥）"\n'
                f'fi\n'
            )
        open(os.path.join(module_dir, 'customize.sh'), 'w', encoding='utf8').write(customize + tail)

        dest = os.path.join(release_dir, v)
        os.makedirs(dest, exist_ok=True)
        zp = os.path.abspath(os.path.join(dest, zip_name[v]))
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zf:
            for top in ('module.prop', 'customize.sh', 'system', 'licenses', 'META-INF'):
                path = os.path.join(module_dir, top)
                files = [path] if os.path.isfile(path) else [
                    os.path.join(dp, f)
                    for dp, _, fs in os.walk(path)
                    for f in sorted(fs)
                ]
                for fpath in files:
                    zf.write(fpath, os.path.relpath(fpath, module_dir))

        shutil.copy(
            os.path.join(build_root, v, 'NotoSansCJK-Regular.ttc'),
            os.path.join(dest, f'NotoSansCJK-Regular-{v}.ttc'),
        )
        shutil.copy(
            os.path.join(build_root, v, 'NotoSerifCJK-Regular.ttc'),
            os.path.join(dest, f'NotoSerifCJK-Regular-{v}.ttc'),
        )
        win_dir = os.path.join(build_root, v, 'windows')
        for fname in os.listdir(win_dir):
            shutil.copy(os.path.join(win_dir, fname), os.path.join(dest, fname))
            if fname.endswith('.ttf'):
                woff2 = os.path.join(dest, fname.replace('.ttf', '.woff2'))
                if not os.path.exists(woff2):
                    font = TTFont(os.path.join(dest, fname))
                    font.flavor = 'woff2'
                    font.save(woff2)
        print('packed', v, zp)


if __name__ == '__main__':
    main()
