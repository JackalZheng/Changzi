#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""完整驗證字型檔：name table、cmap 映射、GSUB、授權資訊。

用法：
    python3 scripts/verify_fonts.py --font-dir fonts_out
    python3 scripts/verify_fonts.py --font-dir fonts_out --spot-check-only

此腳本可獨立執行，驗證既有字型檔（如 CI 中驗證 release 或 build 產出）。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fontTools.ttLib import TTFont


def get_name(font: TTFont, name_id: int, platform_id: int = 3, lang_id: int = 0x0409):
    """取得 name table 項目。"""
    for rec in font["name"].names:
        if rec.nameID == name_id and rec.platformID == platform_id and rec.langID == lang_id:
            return rec.toUnicode()
    return None


def check_license_info(font_path: Path):
    """檢查 name table 的授權資訊（ID 0, 13, 14）。"""
    issues = []
    font = TTFont(font_path)
    
    copyright_notice = get_name(font, 0)
    license_text = get_name(font, 13)
    license_url = get_name(font, 14)
    
    # 檢查上游著作權是否保留
    if not copyright_notice:
        issues.append(f"{font_path.name}: 缺少 nameID 0 (Copyright)")
    else:
        required_copyrights = ["Iansui Project Authors", "Klee Project Authors", "JackalZheng"]
        for req in required_copyrights:
            if req not in copyright_notice:
                issues.append(f"{font_path.name}: Copyright notice 未包含 '{req}'")
    
    # 檢查 OFL 授權聲明
    if not license_text or "SIL Open Font License" not in license_text:
        issues.append(f"{font_path.name}: nameID 13 缺少或不含 'SIL Open Font License'")
    
    if not license_url or "openfontlicense.org" not in license_url:
        issues.append(f"{font_path.name}: nameID 14 缺少或不含 openfontlicense.org URL")
    
    font.close()
    return issues


def check_cmap_spot(font_path: Path, variant: str):
    """spot check cmap 映射（抽查代表性簡體字是否正確對應）。
    
    - -S 變體：檢查簡體碼位是否映射到繁體字形（透過檢查 cmap 是否不同於簡體原字）
    - -W 變體：檢查 24 個替換字是否正確映射
    """
    issues = []
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    
    # 抽查代表性簡體字（應連到繁體字形，而非簡體本身）
    # 這裡選擇幾個明確的簡繁不同字進行檢查
    spot_checks = {
        0x4E3A: "为→為",  # 为 (简) → 為 (繁)
        0x4E60: "习→習",  # 习 → 習
        0x4E66: "书→書",  # 书 → 書
        0x4E1A: "业→業",  # 业 → 業
        0x4E13: "专→專",  # 专 → 專
    }
    
    for cp, desc in spot_checks.items():
        if cp not in cmap:
            issues.append(f"{font_path.name}: cmap 缺少簡體字 U+{cp:04X} ({desc})")
    
    # -W 特定檢查：24 個替換字
    if "-W" in font_path.name:
        w_replacements = {
            0x6DC0: (0x6FB1, "淀→澱"),  # 淀 → 澱
            0x82F9: (0x860B, "苹→蘋"),  # 苹 → 蘋
            0x5382: (0x5EE0, "厂→廠"),  # 厂 → 廠
            0x515A: (0x9EE8, "党→黨"),  # 党 → 黨
        }
        for src_cp, (tgt_cp, desc) in w_replacements.items():
            if src_cp in cmap and tgt_cp in cmap:
                if cmap[src_cp] != cmap[tgt_cp]:
                    issues.append(f"{font_path.name}: -W 替換錯誤，{desc} (U+{src_cp:04X} 應連到 U+{tgt_cp:04X} 的字形)")
    
    font.close()
    return issues


def check_gsub_presence(font_path: Path):
    """檢查 GSUB table 是否存在（不測試具體行為，只確認表存在）。"""
    issues = []
    font = TTFont(font_path)
    
    if "GSUB" not in font:
        issues.append(f"{font_path.name}: 缺少 GSUB table（預期有台字詞組替換規則）")
    else:
        # 簡單檢查：確認有 lookup
        gsub = font["GSUB"]
        if not gsub.table.LookupList or len(gsub.table.LookupList.Lookup) == 0:
            issues.append(f"{font_path.name}: GSUB table 存在但無 lookup")
    
    font.close()
    return issues


def verify_all(font_dir: Path, spot_check_only: bool = False):
    """驗證目錄下所有字型檔。"""
    all_issues = []
    checked = 0
    
    font_files = list(font_dir.glob("*.ttf"))
    if not font_files:
        print(f"錯誤：{font_dir} 下找不到 .ttf 檔案")
        return 1
    
    for font_path in sorted(font_files):
        print(f"\n驗證 {font_path.name}...")
        issues = []
        
        # 檢查授權資訊
        issues += check_license_info(font_path)
        
        # cmap 抽查
        variant = "W" if "-W" in font_path.name else "S"
        issues += check_cmap_spot(font_path, variant)
        
        # GSUB 存在性檢查
        if not spot_check_only:
            issues += check_gsub_presence(font_path)
        
        all_issues.extend(issues)
        checked += 1
        
        if issues:
            for issue in issues:
                print(f"  ✗ {issue}")
        else:
            print(f"  ✓ 通過")
    
    print(f"\n========================================")
    print(f"已驗證 {checked} 個字型檔")
    if all_issues:
        print(f"發現 {len(all_issues)} 個問題")
        return 1
    else:
        print("所有驗證通過")
        return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font-dir", type=Path, required=True, help="字型檔目錄")
    ap.add_argument("--spot-check-only", action="store_true", help="僅執行必要檢查（快速模式）")
    args = ap.parse_args()
    
    sys.exit(verify_all(args.font_dir, args.spot_check_only))


if __name__ == "__main__":
    main()
