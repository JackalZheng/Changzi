#!/usr/bin/env python3
"""mkmod_v2.py — repack the Magisk/KernelSU modules for v2.0.0.

Takes the previous release's module zips as templates (META-INF, customize.sh, licenses are kept
as-is), replaces system/fonts/Noto{Sans,Serif}CJK-Regular.ttc with the new TTCs, and updates
module.prop (version, versionCode; id and author are kept).

usage:
  python mkmod_v2.py --template-dir moe_release --template-tag v1.0.1-noto3-moe \
                     --font-dir release_v2 --out-dir release_v2 --version 2.0.0 --version-code 20000
"""
import argparse, os, re, zipfile, hashlib

MODS = {  # variant: (zip infix, version suffix)
    'S': ('', ''), 'W': ('W-', '-W'), 'plain': ('plain-', '-plain'),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--template-dir', required=True); ap.add_argument('--template-tag', required=True)
    ap.add_argument('--font-dir', required=True); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--version', default='2.0.0'); ap.add_argument('--version-code', default='20000')
    ap.add_argument('--desc-note', default='v2.0.0 (noto3-moe-b3): CJK strokes emboldened +3 units per side (Latin +1.5) '
                    'to compensate the 0.905 scaling of noto3; advances/metrics, cmap, GSUB, quotes and phrase rules identical to noto3-moe;')
    ap.add_argument('--variants', default='S,W,plain')
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    for v in a.variants.split(','):
        infix, suf = MODS[v]
        src = os.path.join(a.template_dir, 'Changzi-CJK-NotoReplace-module-%s%s.zip' % (infix, a.template_tag))
        dst = os.path.join(a.out_dir, 'Changzi-CJK-NotoReplace-module-%sv%s.zip' % (infix, a.version))
        zi = zipfile.ZipFile(src)
        with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zo:
            for it in zi.infolist():
                data = zi.read(it.filename)
                if it.filename == 'module.prop':
                    s = data.decode('utf8')
                    s = re.sub(r'(?m)^version=.*$', 'version=' + a.version + suf, s)
                    s = re.sub(r'(?m)^versionCode=.*$', 'versionCode=' + a.version_code, s)
                    if a.desc_note and a.desc_note not in s:
                        s = re.sub(r'(?m)^(description=.*?)( Remove module \+ reboot to roll back\.)$',
                                   lambda m: m.group(1) + ' ' + a.desc_note + m.group(2), s)
                    data = s.encode('utf8')
                elif it.filename.startswith('system/fonts/'):
                    fn = os.path.basename(it.filename).replace('-Regular.ttc', '-Regular-%s.ttc' % v)
                    data = open(os.path.join(a.font_dir, fn), 'rb').read()
                zo.writestr(it, data, compress_type=zipfile.ZIP_DEFLATED)
        z = zipfile.ZipFile(dst); bad = z.testzip()
        print(os.path.basename(dst), os.path.getsize(dst), 'testzip', bad or 'OK')
        for it in z.infolist():
            if it.filename.startswith('system/fonts/'):
                fn = os.path.basename(it.filename).replace('-Regular.ttc', '-Regular-%s.ttc' % v)
                same = hashlib.sha256(z.read(it.filename)).digest() == hashlib.sha256(open(os.path.join(a.font_dir, fn), 'rb').read()).digest()
                print('  ', it.filename, 'matches', fn, same)


if __name__ == '__main__':
    main()
