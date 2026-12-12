# 源字型取得指南

建置 Changzi-NotoReplace 需要以下源字型。請下載後放入 `--src-dir` 指定的目錄（建議建立 `fonts/` 目錄）。

## 必需字型

### Changzi（常字）

- **檔案**：`Changzi-Regular-S.ttf`、`Changzi-Regular-W.ttf`
- **版本**：v1.0.1 或更新
- **用途**：-S／-W 版本的底本（常字為單一字體／宋體風格；提供 Sans／Serif 兩個系統檔名僅為取代 Android 檔名）
- **授權**：SIL OFL 1.1（無保留名稱）
- **下載**：[Changzi Releases](https://github.com/JackalZheng/Changzi/releases)

### IansuiMOE

- **檔案**：`IansuiMOE-Regular.ttf`
- **用途**：plain 版本的底本（Changzi-S 轉換前的未簡轉繁版本）
- **授權**：SIL OFL 1.1
- **取得方式**：未公開發布；若需建置 plain 版本，請聯繫專案維護者

## 補字用源字型

### 霞鶩文楷系列

#### LXGW WenKai（簡體中文）

- **檔案**：`LXGWWenKai-Regular.ttf`
- **版本**：v1.330 或更新
- **用途**：簡體中文補字
- **授權**：SIL OFL 1.1（**保留名稱「霞鶩／LXGW」**）
- **下載**：<https://github.com/lxgw/LxgwWenKai/releases>
- **注意**：本專案輸出字型不使用「霞鶩／LXGW」名稱，符合 OFL 保留名稱規定

#### LXGW WenKai TC（繁體中文）

- **檔案**：`LXGWWenKaiTC-Regular.ttf`
- **版本**：v1.015 或更新
- **用途**：繁體中文補字、符號
- **授權**：SIL OFL 1.1（**保留名稱**）
- **下載**：<https://github.com/lxgw/LxgwWenkaiTC/releases>

#### LXGW WenKai KR（韓文）

- **檔案**：`LXGWWenKaiKR-Regular.ttf`
- **版本**：v1.001 或更新
- **用途**：韓文諺文（Hangul）
- **授權**：SIL OFL 1.1（**保留名稱**）
- **下載**：<https://github.com/lxgw/LxgwWenkaiKR/releases>

### Klee One（日文）

- **檔案**：`KleeOne-SemiBold.ttf`
- **版本**：v1.001 或更新
- **用途**：JP 面日文漢字與假名（取代 Noto 的日文字形）
- **授權**：SIL OFL 1.1
- **下載**：<https://github.com/fontworks-fonts/Klee/releases>
- **注意**：
  - 需要 SemiBold 字重（`KleeOne-SemiBold.ttf`）
  - 腳本會自動縮放 1.10 倍以對齊常字字重

### 全字庫正楷體（CJK Ext-B）

- **檔案**：`TW-Kai-Ext-B-98_1.ttf`
- **版本**：98_1（2009 年版本，包含 CJK Ext-B）
- **用途**：CJK Ext-B 罕用字（U+20000–U+2A6DF）
- **授權**：OGDL-TW 1.0 / OFL 1.1
- **下載**：[全字庫網站](https://data.gov.tw/dataset/5961) 或 [CNS11643 中文全字庫](https://www.cns11643.gov.tw/wordSearch.jsp?ID=66)
- **注意**：
  - 需要包含 Ext-B 的版本（檔名含 `Ext-B` 或 `98_1`）
  - 較新版本（如 109_1）未測試，建議使用 98_1

### Noto Sans CJK TC（備援補字）

- **檔案**：`NotoSansCJKtc-Regular.ttf`
- **版本**：Version 2.004 或更新
- **用途**：最後備援補字（罕用符號、韓文組合字母等）
- **授權**：SIL OFL 1.1
- **下載**：<https://github.com/notofonts/noto-cjk/releases>
- **注意**：
  - 需要**單一語言**版本的 `NotoSansCJKtc-Regular.ttf`（Traditional Chinese），**不是** `NotoSansCJK-Regular.ttc`（多語言 TTC）
  - 或從 Google Fonts 下載：<https://fonts.google.com/noto/specimen/Noto+Sans+TC>

## 下載腳本（建議）

```bash
#!/bin/bash
# download_sources.sh - 下載所有必需的源字型（除 IansuiMOE 外）

set -e
mkdir -p fonts
cd fonts

echo "下載 LXGW WenKai..."
curl -L -o LXGWWenKai-Regular.ttf \
  "https://github.com/lxgw/LxgwWenKai/releases/download/v1.330/LXGWWenKai-Regular.ttf"

echo "下載 LXGW WenKai TC..."
curl -L -o LXGWWenKaiTC-Regular.ttf \
  "https://github.com/lxgw/LxgwWenkaiTC/releases/download/v1.015/LXGWWenKaiTC-Regular.ttf"

echo "下載 LXGW WenKai KR..."
curl -L -o LXGWWenKaiKR-Regular.ttf \
  "https://github.com/lxgw/LxgwWenkaiKR/releases/download/v1.001/LXGWWenKaiKR-Regular.ttf"

echo "下載 Klee One SemiBold..."
curl -L -o klee.zip \
  "https://github.com/fontworks-fonts/Klee/releases/download/v1.001/Klee.zip"
unzip -j klee.zip "Klee/KleeOne-SemiBold.ttf" -d .
rm klee.zip

echo "下載 Noto Sans CJK TC..."
curl -L -o noto.zip \
  "https://github.com/notofonts/noto-cjk/releases/download/Sans2.004/03_NotoSansCJK-TTF-VF.zip"
unzip -j noto.zip "Variable/OTC/NotoSansCJKtc-Regular.ttf" -d . || \
  unzip -j noto.zip "NotoSansCJKtc-Regular.ttf" -d .
rm noto.zip

echo ""
echo "請手動下載以下字型："
echo "1. Changzi-Regular-S.ttf: https://github.com/JackalZheng/Changzi/releases"
echo "2. TW-Kai-Ext-B-98_1.ttf: https://data.gov.tw/dataset/5961"
echo ""
echo "下載完成後，所有字型應在 fonts/ 目錄中。"
```

## 授權遵守檢查清單

建置前請確認：

- [ ] 所有源字型已下載並放在 `--src-dir` 目錄
- [ ] 已閱讀各字型的 OFL 授權條款
- [ ] 了解霞鶩文楷系列有保留名稱「霞鶩／LXGW」
- [ ] 輸出字型使用的家族名為 `Changzi CJK *`，不含任何保留名稱
- [ ] 輸出字型的 name table 已正確標註所有上游著作權

## 版本資訊驗證

```bash
# 驗證字型檔案的版本與 name table
for font in fonts/*.ttf; do
  echo "=== $(basename "$font") ==="
  ttx -t name -o - "$font" | grep -E '(nameID="4"|nameID="5"|nameID="6")'
done
```

## 常見問題

### Q: 能否用 Noto Sans CJK Regular.ttc（多語言 TTC）取代單一語言版本？

A: 不行。腳本需要 `NotoSansCJKtc-Regular.ttf`（單一語言 TTF），因為它只用來補少數字符，不需要多語言版本的所有面。

### Q: 全字庫正楷體有多個版本（98_1、109_1），該用哪個？

A: 建議使用 **98_1** 版本，因為它是腳本開發時測試的版本。109_1 未測試，可能需要調整腳本的字型名稱或度量參數。

### Q: 為何 IansuiMOE-Regular.ttf 未公開發布？

A: IansuiMOE 是 Changzi-S 轉換前的中間檔案，包含未處理的簡繁混合字形。由於其非最終產品且可能造成混淆，僅用於 plain 版本建置，不單獨發布。若需建置 plain 版本，請聯繫專案維護者或直接使用 Release assets 中的預建置檔。

### Q: 下載的字型檔名不完全一致（如 `KleeOne-SemiBold.ttf` vs `Klee-SemiBold.ttf`）怎麼辦？

A: 請重命名為腳本要求的檔名。腳本依賴精確的檔名來識別源字型。

---

**最後更新**：2026-12-09  
**維護者**：JackalZheng
