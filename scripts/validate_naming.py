#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""驗證 naming.json、檔案名稱與字型內嵌 name table 的一致性。

用法：
    python3 scripts/validate_naming.py --font-dir fonts_out
    python3 scripts/validate_naming.py --font-dir fonts_out --naming scripts/naming.json

失敗時回傳非零 exit code。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont


def get_name(font: TTFont, name_id: int, platform_id: int = 3, plat_enc_id: int = 1, lang_id: int = 0x0409):
    """取得指定 name table 項目（預設 Windows English）。"""
    for rec in font["name"].names:
        if rec.nameID == name_id and rec.platformID == platform_id and rec.platEncID == plat_enc_id and rec.langID == lang_id:
            return rec.toUnicode()
    return None


def validate_font(font_path: Path, expected_names: dict):
    """驗證單一字型檔。

    expected_names: {
        "file": "Changzi-Regular-S.ttf",
        "ps": "Changzi-Regular-S",
        "family_en": "Changzi S",
        "family_zh_hant": "常字-S",
    }
    """
    issues = []
    
    # 檢查檔案存在且名稱正確
    if not font_path.exists():
        issues.append(f"檔案不存在: {font_path}")
        return issues
    
    if font_path.name != expected_names["file"]:
        issues.append(f"檔名錯誤: 實際 {font_path.name}，預期 {expected_names['file']}")
    
    # 開啟字型檢查內嵌名稱
    try:
        font = TTFont(font_path)
    except Exception as e:
        issues.append(f"無法開啟字型 {font_path.name}: {e}")
        return issues
    
    # nameID 6: PostScript name
    ps_name = get_name(font, 6)
    if ps_name != expected_names["ps"]:
        issues.append(f"{font_path.name}: PostScript name 不符，實際 '{ps_name}'，預期 '{expected_names['ps']}'")
    
    # nameID 1: Family name (English)
    family_en = get_name(font, 1, platform_id=3, lang_id=0x0409)
    if family_en != expected_names["family_en"]:
        issues.append(f"{font_path.name}: Family name (en) 不符，實際 '{family_en}'，預期 '{expected_names['family_en']}'")
    
    # nameID 1: Family name (Traditional Chinese)
    family_zh = get_name(font, 1, platform_id=3, lang_id=0x0404)
    if family_zh != expected_names["family_zh_hant"]:
        issues.append(f"{font_path.name}: Family name (zh-Hant) 不符，實際 '{family_zh}'，預期 '{expected_names['family_zh_hant']}'")
    
    # nameID 4: Full name (should match family for Regular weight)
    full_name_en = get_name(font, 4, platform_id=3, lang_id=0x0409)
    if full_name_en != expected_names["family_en"]:
        issues.append(f"{font_path.name}: Full name (en) 不符，實際 '{full_name_en}'，預期 '{expected_names['family_en']}'")
    
    # nameID 3: Unique ID (應包含 PS name)
    unique_id = get_name(font, 3)
    if unique_id and expected_names["ps"] not in unique_id:
        issues.append(f"{font_path.name}: Unique ID '{unique_id}' 未包含 PS name '{expected_names['ps']}'")
    
    font.close()
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font-dir", type=Path, required=True, help="字型輸出目錄")
    ap.add_argument("--naming", type=Path, default=Path(__file__).parent / "naming.json", help="naming.json 路徑")
    args = ap.parse_args()
    
    # 載入 naming.json
    naming = json.loads(args.naming.read_text(encoding="utf-8"))
    
    all_issues = []
    checked = 0
    
    # 為每個家族與變體產生預期名稱並驗證
    for fam_key, fam_data in naming["families"].items():
        for variant in naming["variant_suffix"].values():
            # 組合預期名稱
            ps_expected = f"{fam_data['ps']}-{variant}"
            file_expected = f"{fam_data['file']}-{variant}.ttf"
            family_en = f"{fam_data['en']} {variant}"
            family_zh_hant = f"{fam_data['zh_hant']}-{variant}"
            
            font_path = args.font_dir / file_expected
            expected = {
                "file": file_expected,
                "ps": ps_expected,
                "family_en": family_en,
                "family_zh_hant": family_zh_hant,
            }
            
            issues = validate_font(font_path, expected)
            all_issues.extend(issues)
            checked += 1
            
            if not issues:
                print(f"✓ {file_expected}")
            else:
                for issue in issues:
                    print(f"✗ {issue}")
    
    print(f"\n已檢查 {checked} 個字型")
    if all_issues:
        print(f"發現 {len(all_issues)} 個問題")
        sys.exit(1)
    else:
        print("所有命名檢查通過")


if __name__ == "__main__":
    main()
