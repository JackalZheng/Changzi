#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Changzi（常字）字型建置腳本。

輸入：兩個 -S 字型（逐字簡轉繁、一簡多繁保留簡體）：
    Regular 與 Mono，檔名不拘（IansuiMOE-*-S.ttf 或 Changzi-*-S.ttf 皆可）。
輸出（--out-dir）：
    Changzi-Regular-S.ttf / .woff2       Changzi-Regular-W.ttf / .woff2
    Changzi-Mono-Regular-S.ttf / .woff2  Changzi-Mono-Regular-W.ttf / .woff2
    changzi_s_vs_w_sample.png            預覽圖
    w_multi_decision.tsv                 80 個一簡多繁字的逐字決定
    checksums.txt                        SHA-256 校驗和

規則：
  -S：只改 name table（家族名、PostScript 名、著作權、授權），其餘表不動。
  -W：在 -S 的基礎上，對 STMulti1/2 的 80 個一簡多繁字，若候選繁體中
      「恰好一個」屬教育部《常用國字標準字體表》4,808 字，則把簡體碼位的
      cmap 連到該繁體字形；另依 data/w_overrides.json 的人工決定調整。
      除 cmap 與 name 外，GSUB／GPOS／glyf／度量等表與 -S 位元組相同。

命名、著作權與授權欄位全部由 scripts/naming.json 參數化，
資料與人工決定在 data/，不寫死任何絕對路徑。

用法：
    python3 scripts/build_changzi.py \
        --s-regular IansuiMOE-Regular-S.ttf \
        --s-mono IansuiMOE-Mono-Regular-S.ttf \
        --out-dir fonts_out
需求：fonttools[woff]、brotli、Pillow。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

REPO = Path(__file__).resolve().parent.parent
MANAGED_IDS = {0, 1, 3, 4, 6, 13, 14}


# ───────────────────────── 資料載入 ─────────────────────────

def load_moe_4808(csv_path: Path):
    moe, mismatches = set(), []
    with csv_path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cp = int(row["Unicode"].strip(), 16)
            moe.add(chr(cp))
            if ord(row["常用字"]) != cp:
                mismatches.append((row["流水序"], row["Unicode"], chr(cp), row["常用字"]))
    if len(moe) != 4808:
        raise SystemExit(f"expected 4808 codepoints, got {len(moe)}")
    return moe, mismatches


def load_multi(data_dir: Path):
    items = []
    for name in ("STMulti1.txt", "STMulti2.txt"):
        path = data_dir / name
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            items.append((line, name.split(".")[0], f"{name}:{i}"))
    return items


def load_mapping(tsv_path: Path):
    with tsv_path.open(encoding="utf-8-sig") as f:
        return {row["source"]: row for row in csv.DictReader(f, delimiter="\t")}


def classify(moe, items, mapping, overrides):
    rows = []
    for ch, group, loc in items:
        cands = [c for c in mapping[ch]["all_candidates"].split("/") if c]
        flags = ["Y" if c in moe else "N" for c in cands]
        common = [c for c in cands if c in moe]
        if len(common) == 1:
            target = common[0]
            if target == ch:
                decision, reason = "保留", "候選中恰好一個常用字，且即簡體本身，無需改 cmap"
            else:
                decision, reason = "替換", f"候選中恰好一個常用字「{target}」，簡體碼位改連至該字形"
        elif not common:
            target, decision, reason = ch, "保留", "候選中沒有常用字，維持簡體"
        else:
            target, decision = ch, "保留"
            reason = f"候選中有 {len(common)} 個常用字（{'/'.join(common)}），維持簡體"
        rows.append({
            "source": ch, "source_codepoint": f"U+{ord(ch):04X}", "group": group,
            "stmulti_loc": loc, "candidates": "/".join(cands),
            "candidate_in_4808": "/".join(flags), "common_candidates": "/".join(common),
            "n_common": str(len(common)), "decision": decision, "target": target,
            "target_codepoint": f"U+{ord(target):04X}", "reason": reason,
        })
    by_src = {r["source"]: r for r in rows}
    for ov in overrides:
        row = by_src.get(ov["source"])
        if row is None:
            raise SystemExit(f"override for {ov['source']} not in STMulti lists")
        if ov.get("decision"):
            row["decision"], row["target"] = ov["decision"], ov["target"]
            row["target_codepoint"] = f"U+{ord(ov['target']):04X}"
        row["reason"] = ov["reason"]
    return rows


def write_tsv(rows, path: Path):
    fields = ["source", "source_codepoint", "group", "stmulti_loc", "candidates",
              "candidate_in_4808", "common_candidates", "n_common", "decision",
              "target", "target_codepoint", "reason"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ───────────────────────── 字型操作 ─────────────────────────

def apply_names(font: TTFont, fam: dict, variant: str, naming: dict):
    """以 naming.json 重寫 name table 的 0/1/3/4/6/13/14 號；2、5 號原樣保留。"""
    name = font["name"]
    vsuf = naming["variant_suffix"][variant]
    hant = {int(x, 16) for x in naming["zh_hant_langs"]}
    hans = {int(x, 16) for x in naming["zh_hans_langs"]}

    targets = sorted({(r.platformID, r.platEncID, r.langID) for r in name.names if r.nameID == 1})
    if not targets:
        raise SystemExit("input font has no nameID 1 records")
    name.names = [r for r in name.names if r.nameID not in MANAGED_IDS]

    en_family = f"{fam['en']} {vsuf}"
    ps = f"{fam['ps']}-{vsuf}"
    for plat, enc, lang in targets:
        if plat == 1 or lang == 0x0409:
            name.setName(naming["copyright"], 0, plat, enc, lang)
            name.setName(en_family, 1, plat, enc, lang)
            name.setName(f"{naming['unique_id_version']};{ps}", 3, plat, enc, lang)
            name.setName(en_family, 4, plat, enc, lang)
            name.setName(ps, 6, plat, enc, lang)
            name.setName(naming["license"], 13, plat, enc, lang)
            name.setName(naming["license_url"], 14, plat, enc, lang)
        elif lang in hant or lang in hans:
            zh = f"{fam['zh_hant'] if lang in hant else fam['zh_hans']}-{vsuf}"
            name.setName(zh, 1, plat, enc, lang)
            name.setName(zh, 4, plat, enc, lang)
        else:
            raise SystemExit(f"unexpected name language 0x{lang:04X}")


def check_names(font: TTFont, naming: dict):
    issues = []
    bad = [s.lower() for s in naming["forbidden_in_family_names"]]
    for rec in font["name"].names:
        if rec.nameID in (1, 3, 4, 6, 16, 17):
            s = rec.toUnicode().lower()
            for b in bad:
                if b in s:
                    issues.append(f"nameID {rec.nameID} lang 0x{rec.langID:04X} contains '{b}': {rec.toUnicode()}")
    ids = {r.nameID for r in font["name"].names}
    for need in (0, 1, 3, 4, 6, 13, 14):
        if need not in ids:
            issues.append(f"nameID {need} missing")
    return issues


def relink_cmap(font: TTFont, relinks):
    best = font.getBestCmap()
    for src, tgt in relinks:
        sc, tc = ord(src), ord(tgt)
        if tc not in best:
            raise SystemExit(f"target {tgt} U+{tc:04X} missing from font cmap")
        n = 0
        for table in font["cmap"].tables:
            if sc in table.cmap:
                table.cmap[sc] = best[tc]
                n += 1
        if n == 0:
            raise SystemExit(f"source {src} U+{sc:04X} not in any cmap subtable")


def raw_digests(path: Path):
    f = TTFont(path, lazy=True)
    out = {t: f.reader[t] for t in f.reader.keys()}
    f.close()
    return out


def verify_tables(src: Path, dst: Path, allow: set[str]):
    """除 allow 內的表之外，其餘表須逐位元組相同；head 只允許 checkSumAdjustment 不同。"""
    a, b = raw_digests(src), raw_digests(dst)
    issues = []
    for tag in sorted(set(a) | set(b)):
        if tag not in a or tag not in b:
            issues.append(f"table presence differs: {tag}")
            continue
        if tag in allow:
            continue
        da, db = a[tag], b[tag]
        if tag == "head":
            da, db = da[:8] + b"\0\0\0\0" + da[12:], db[:8] + b"\0\0\0\0" + db[12:]
        if hashlib.sha256(da).digest() != hashlib.sha256(db).digest():
            issues.append(f"table {tag} changed")
    return issues


def verify_w(s_path: Path, w_path: Path, rows):
    s, w = TTFont(s_path), TTFont(w_path)
    issues = []
    sb, wb = s.getBestCmap(), w.getBestCmap()
    relink = {r["source"]: r["target"] for r in rows if r["decision"] == "替換"}
    keep = [r["source"] for r in rows if r["decision"] == "保留"]
    for src, tgt in relink.items():
        sc, tc = ord(src), ord(tgt)
        if wb.get(sc) != wb.get(tc):
            issues.append(f"W {src} glyph != target {tgt} glyph")
        if wb.get(tc) != sb.get(tc):
            issues.append(f"W {tgt} glyph changed from S")
    for src in keep:
        if wb.get(ord(src)) != sb.get(ord(src)):
            issues.append(f"kept {src} cmap changed")
    if set(sb) != set(wb):
        issues.append("cmap key set differs")
    skip = {ord(c) for c in relink}
    n = sum(1 for cp in sb if cp not in skip and sb[cp] != wb.get(cp))
    if n:
        issues.append(f"non-relink cmap diffs: {n}")
    for table in w["cmap"].tables:
        for src, tgt in relink.items():
            sc, tc = ord(src), ord(tgt)
            if sc in table.cmap and tc in table.cmap and table.cmap[sc] != table.cmap[tc]:
                issues.append(f"cmap subtable {table.platformID}/{table.platEncID}: {src}!={tgt}")
    s.close(); w.close()
    # 除 cmap／name／head 校驗和外，其餘表須與 S 相同
    issues += verify_tables(s_path, w_path, {"cmap", "name"})
    return issues


# ───────────────────────── 預覽圖 ─────────────────────────

def render_sample(s_ttf: Path, w_ttf: Path, rows, out_png: Path):
    from PIL import Image, ImageDraw, ImageFont
    relink = [r for r in rows if r["decision"] == "替換"]
    keep_map = {r["source"]: r for r in rows if r["decision"] == "保留"}
    keep_examples = [keep_map[c] for c in "涂苧跖里干台发历后余几划占皂吃" if c in keep_map]

    font_s = ImageFont.truetype(str(s_ttf), 56)
    font_w = ImageFont.truetype(str(w_ttf), 56)
    font_lb = ImageFont.truetype(str(w_ttf), 28)
    font_sm = ImageFont.truetype(str(w_ttf), 22)
    col_w, row_h, header = 1080, 72, 200
    n_rows = 2 + len(relink) + 2 + len(keep_examples) + 3
    img = Image.new("RGB", (col_w, header + n_rows * row_h + 80), "white")
    d = ImageDraw.Draw(img)
    y = 24
    d.text((40, y), "Changzi 常字 Regular  -S vs -W", font=font_lb, fill="black")
    y += 40
    d.text((40, y), "一簡多繁：候選繁體中恰好一個屬教育部常用國字（4808）則替換", font=font_sm, fill="#333")
    y += 32
    d.text((40, y), "常用字表：《常用國字標準字體表》／教育部語文成果入口網 2025-09-16 ODS", font=font_sm, fill="#333")
    d.text((40, header - 40), "替換（24）  左 -S，中 -W，右 目標繁體", font=font_lb, fill="black")
    y = header

    def row(y, label, a, b, c, note):
        d.text((20, y + 16), label, font=font_sm, fill="#444")
        d.text((160, y), a, font=font_s, fill="#888")
        d.text((280, y), b, font=font_w, fill="#111")
        d.text((400, y), c, font=font_w, fill="#064")
        d.text((520, y + 18), note, font=font_sm, fill="#444")

    for r in relink:
        row(y, f"{r['source']} U+{ord(r['source']):04X}", r["source"], r["source"], r["target"],
            f"{r['source']}→{r['target']}  候選 {r['candidates']}  常用 {r['common_candidates']}")
        y += row_h
    y += 16
    d.text((40, y), "保留示例（多個常用或沒有常用，維持簡體）", font=font_lb, fill="black")
    y += 48
    for r in keep_examples:
        row(y, f"{r['source']} U+{ord(r['source']):04X}", r["source"], r["source"], r["source"],
            f"常用 {r['common_candidates'] or '無'} ／候選 {r['candidates']}")
        y += row_h
    y += 16
    d.text((40, y), "詞組（台字詞組 GSUB 沿用 -S：台風→颱風、櫃檯 等）", font=font_lb, fill="black")
    y += 48
    for phrase in ("台風", "台燈", "櫃檯"):
        d.text((20, y + 16), phrase, font=font_sm, fill="#444")
        d.text((160, y), phrase, font=font_s, fill="#888")
        d.text((400, y), phrase, font=font_w, fill="#111")
        y += row_h
    img.crop((0, 0, col_w, min(img.height, y + 40))).save(out_png)


# ───────────────────────── 主流程 ─────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--s-regular", required=True, type=Path)
    ap.add_argument("--s-mono", required=True, type=Path)
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--naming", type=Path, default=REPO / "scripts" / "naming.json")
    ap.add_argument("--data-dir", type=Path, default=REPO / "data")
    ap.add_argument("--moe-csv", type=Path, default=None)
    ap.add_argument("--no-sample", action="store_true", help="不產生預覽圖（不需要 Pillow）")
    args = ap.parse_args()

    naming = json.loads(args.naming.read_text(encoding="utf-8"))
    data = args.data_dir
    moe_csv = args.moe_csv or data / "moe_4808" / "moe_common_4808.csv"
    overrides = json.loads((data / "w_overrides.json").read_text(encoding="utf-8"))["overrides"]
    args.out_dir.mkdir(parents=True, exist_ok=True)

    moe, mism = load_moe_4808(moe_csv)
    rows = classify(moe, load_multi(data), load_mapping(data / "s_effective_mapping.tsv"), overrides)
    relinks = [(r["source"], r["target"]) for r in rows if r["decision"] == "替換"]
    write_tsv(rows, args.out_dir / "w_multi_decision.tsv")
    print(f"classified {len(rows)}: relink={len(relinks)} keep={len(rows) - len(relinks)}; MOE mismatches={mism}")

    total_issues = 0
    outputs = {}
    all_files = []  # 用於產生校驗和
    
    for key, src in (("regular", args.s_regular), ("mono", args.s_mono)):
        fam = naming["families"][key]
        for variant in ("S", "W"):
            font = TTFont(src, recalcBBoxes=False, recalcTimestamp=False)
            if variant == "W":
                relink_cmap(font, relinks)
            apply_names(font, fam, variant, naming)
            
            # 儲存 TTF
            dst_ttf = args.out_dir / f"{fam['file']}-{variant}.ttf"
            font.save(dst_ttf)
            all_files.append(dst_ttf)
            
            # 儲存 WOFF2
            dst_woff2 = args.out_dir / f"{fam['file']}-{variant}.woff2"
            font.flavor = "woff2"
            font.save(dst_woff2)
            all_files.append(dst_woff2)
            
            font.close()
            
            # 驗證 TTF
            issues = check_names(TTFont(dst_ttf, lazy=True), naming)
            if variant == "S":
                issues += verify_tables(src, dst_ttf, {"name"})
            else:
                issues += verify_w(src, dst_ttf, rows)
            outputs[(key, variant)] = dst_ttf
            total_issues += len(issues)
            print(f"wrote {dst_ttf.name} {dst_ttf.stat().st_size} bytes, {dst_woff2.name} {dst_woff2.stat().st_size} bytes; issues={len(issues)}")
            for i in issues:
                print("  ISSUE:", i)

    if not args.no_sample:
        png = args.out_dir / "changzi_s_vs_w_sample.png"
        render_sample(outputs[("regular", "S")], outputs[("regular", "W")], rows, png)
        print("sample", png)
        all_files.append(png)
    
    if total_issues:
        sys.exit(f"{total_issues} issue(s)")
    
    # 產生 SHA-256 校驗和
    checksums_file = args.out_dir / "checksums.txt"
    with checksums_file.open("w", encoding="utf-8") as f:
        f.write(f"# SHA-256 checksums generated by build_changzi.py\n")
        f.write(f"# Date: {__import__('datetime').datetime.now(tz=__import__('datetime').timezone.utc).isoformat()}\n\n")
        for file_path in sorted(all_files, key=lambda p: p.name):
            if file_path.exists():
                digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
                f.write(f"{digest}  {file_path.name}\n")
    print(f"\nwrote checksums to {checksums_file.name}")
    
    # 驗證命名一致性（naming.json vs 檔名 vs 內嵌 name table）
    print("\nvalidating naming consistency...")
    import subprocess
    result = subprocess.run([
        sys.executable, str(REPO / "scripts" / "validate_naming.py"),
        "--font-dir", str(args.out_dir),
        "--naming", str(args.naming)
    ], capture_output=False)
    if result.returncode != 0:
        sys.exit(f"naming validation failed")
    
    print("OK: all checks passed")


if __name__ == "__main__":
    main()
