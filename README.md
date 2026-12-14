# Changzi 常字

以[芫荽（Iansui）](https://github.com/ButTaiwan/iansui)為基礎、依教育部《常用國字標準字體表》處理一簡多繁的衍生字型。

> **非官方聲明**：本專案是個人維護的衍生版本（modified version），與芫荽專案（The Iansui Project Authors）、Fontworks（Klee）及教育部皆無隸屬或背書關係。「Klee」是 Fontworks 的商標。

字型授權為 [SIL Open Font License 1.1](OFL.txt)。**本專案不宣告 Reserved Font Name**；上游芫荽（現行版）與 Klee 的 OFL 也都沒有宣告。字型檔不放在 git 內，請到 [Releases](https://github.com/JackalZheng/Changzi/releases) 下載。

## 字型

| 家族名（英） | 家族名（中） | PostScript 名 | Release 檔名 |
|---|---|---|---|
| Changzi S | 常字-S | Changzi-Regular-S | `Changzi-Regular-S.ttf` |
| Changzi W | 常字-W | Changzi-Regular-W | `Changzi-Regular-W.ttf` |
| Changzi Mono S | 常字等寬-S | Changzi-Mono-Regular-S | `Changzi-Mono-Regular-S.ttf` |
| Changzi Mono W | 常字等寬-W | Changzi-Mono-Regular-W | `Changzi-Mono-Regular-W.ttf` |

簡體語系（0x0804／0x1004）的中文名與繁體相同，皆為「常字等寬-S／-W」。

## GSUB 功能相容性

本字型包含的 GSUB 規則（來自上游芫荽）主要為「台」字詞組替換（如「台風」→「颱風」、「櫃檯」等）。以下為目前已知的相容性狀態：

| 環境 | GSUB 支援 | 備註 |
|------|----------|------|
| **瀏覽器** |  |  |
| Chrome / Edge (Blink) | ✓ 支援 | 已驗證詞組替換正常 |
| Firefox | ✓ 支援 | 已驗證詞組替換正常 |
| Safari | 未測試 | 預期支援（WebKit 採用 HarfBuzz） |
| **桌面環境** |  |  |
| Windows (DirectWrite) | 未測試 | 需實測確認 |
| macOS (CoreText) | 未測試 | 需實測確認 |
| Linux (HarfBuzz) | ✓ 支援 | 預期正常（上游芫荽已測試） |
| **編輯器與終端** |  |  |
| VS Code | 未測試 | 依平台而定 |
| Windows Terminal | 未測試 | 需實測確認 |
| kitty | 未測試 | 採用 HarfBuzz，預期支援 |
| iTerm2 | 未測試 | 需實測確認 |

**注意事項：**
- 上表僅標註「✓ 支援」的項目經過實際測試或上游專案已驗證；「未測試」表示理論上應支援但尚未在本專案 CI 中驗證。
- GSUB 規則是否生效取決於排版引擎（如 HarfBuzz、CoreText、DirectWrite）的支援程度與應用程式的實作方式。
- 若發現特定環境下 GSUB 未正常作用，歡迎回報 issue。

## -S 與 -W 的規則

- **-S**：逐字把簡體碼位連到繁體字形。**一簡多繁的 80 個字**（`data/STMulti1.txt`、`data/STMulti2.txt`）保留簡體，不替換。另有「台」詞組 GSUB：台風→颱風、櫃檯 等，依詞組上下文換成颱／檯。
- **-W**：在 -S 的基礎上，對那 80 個字，若候選繁體中**恰好只有一個**屬於教育部 4,808 常用字，就把簡體碼位連到該繁體字形（只改 cmap，字形輪廓不動）。候選中沒有常用字、或有兩個以上常用字的，維持簡體。
  - 人工決定（`data/w_overrides.json`）：**荐→薦**（薦不在 4,808，仍依決定替換）；**涂** 保留（不改塗）；**苧、跖** 維持原字；**台** 維持原字，由 GSUB 依詞組處理。
- 除 cmap 與 name 外，-S 與 -W 的 GSUB／GPOS／glyf／度量等表位元組相同（`scripts/compare_tables.py` 可驗證）。

### ⚠️ 重要限制

**-S 與 -W 的簡繁轉換僅為字碼層級的 cmap 映射，不是文本轉換：**

- **無文意理解**：僅依字碼（Unicode codepoint）逐字對應，無法辨識詞彙語境。例如「干涉」的「干」（U+5E72）在所有情境下都會連到同一個字形。
- **GSUB 詞組規則有限**：雖有少數詞組替換（如「台風」→「颱風」），但這些規則數量極少，且依賴排版引擎支援 GSUB lookup；不能視為通用的詞彙層級轉換。
- **無分詞能力**：字型無法執行中文分詞，無法依「後面」（方位詞）vs「後麵」（麵條）等語境調整字形。
- **非文本轉換替代品**：若需要正確的簡繁轉換（考慮詞彙、語境、地區用語差異），應使用專門的文本轉換工具（如 OpenCC），而非依賴字型的 cmap 映射。

**設計目標：**  
-S 與 -W 的設計目標是讓**既有簡體文本**在顯示時呈現繁體字形（供閱讀辨識用途），而非作為文本轉換方案。如需編輯或產生繁體文本，請在文本層級進行轉換後再套用字型。

### -W 替換的 24 個字

| 簡 | 改連至 | 候選繁體 |
|---|---|---|
| 淀 | 澱 | 澱/淀 |
| 苹 | 蘋 | 蘋/苹 |
| 厂 | 廠 | 廠/厂 |
| 党 | 黨 | 黨/党 |
| 万 | 萬 | 萬/万 |
| 丰 | 豐 | 丰/豐 |
| 腌 | 醃 | 醃/腌 |
| 种 | 種 | 種 |
| 筑 | 築 | 築/筑 |
| 杠 | 槓 | 槓/杠 |
| 据 | 據 | 據/据 |
| 柜 | 櫃 | 櫃 |
| 涌 | 湧 | 湧/涌 |
| 熏 | 燻 | 熏/燻 |
| 侄 | 姪 | 侄/姪 |
| 腊 | 臘 | 臘/腊 |
| 广 | 廣 | 廣/广 |
| 荐 | 薦 | 薦/荐 |
| 膻 | 羶 | 羶/膻 |
| 确 | 確 | 確 |
| 适 | 適 | 適/适 |
| 胜 | 勝 | 勝/胜 |
| 叶 | 葉 | 葉/叶 |
| 价 | 價 | 價/价 |

其餘 56 個維持簡體，逐字依據見 [`data/w_multi_decision.tsv`](data/w_multi_decision.tsv)，80 字清單見 [`data/s_multi_list.md`](data/s_multi_list.md)。對照預覽：

![S vs W](docs/changzi_s_vs_w_sample.png)

## 建置與驗證

### 建置字型

**需求：** Python 3、`fonttools[woff]`、`brotli`、`Pillow`

```bash
pip install fonttools[woff] brotli Pillow

python3 scripts/build_changzi.py \
    --s-regular <-S Regular 字型> \
    --s-mono <-S Mono 字型> \
    --out-dir fonts_out
```

**產出：**
- **TTF**：`Changzi-Regular-S.ttf`、`Changzi-Regular-W.ttf`、`Changzi-Mono-Regular-S.ttf`、`Changzi-Mono-Regular-W.ttf`
- **WOFF2**：對應的 `.woff2` 檔（網頁字型格式，檔案更小）
- **校驗和**：`checksums.txt`（SHA-256）
- **決策表**：`w_multi_decision.tsv`（80 個一簡多繁字的逐字決定）
- **預覽圖**：`changzi_s_vs_w_sample.png`

**說明：**
- 輸入的 -S 字型可以是 Release 的 `Changzi-*-S.ttf`（或改名前的 `IansuiMOE-*-S.ttf`），腳本會依 `scripts/naming.json` 重寫 name table 的 0／1／3／4／6／13／14 號。
- 自動驗證：名稱一致性、-S 與輸入除 name 外位元組相同、-W 與 -S 除 cmap／name 外位元組相同、24 個替換都正確連結。
- 改字型名、著作權或授權欄位只需改 `scripts/naming.json`。人工決定改 `data/w_overrides.json`。
- 本專案**沒有收錄**把芫荽轉成 -S 的 FontForge 轉換流程（來源與授權另計），所以 -S 字型請直接取用 Release 檔。

### 獨立驗證腳本

驗證既有字型檔（如 CI 或 release 檔案）：

```bash
# 完整驗證（name table、cmap、GSUB、授權資訊）
python3 scripts/verify_fonts.py --font-dir fonts_out

# 命名一致性檢查（naming.json vs 檔名 vs 內嵌名稱）
python3 scripts/validate_naming.py --font-dir fonts_out
```

### GitHub Actions CI

本專案包含 CI 工作流程（`.github/workflows/build-and-verify.yml`），每次 push 或 PR 時自動：
1. 從最新 release 下載 -S 字型作為輸入
2. 執行 `build_changzi.py` 產生 TTF + WOFF2
3. 驗證字型名稱、cmap 映射、GSUB、授權資訊
4. 驗證 SHA-256 校驗和
5. 上傳 artifacts（字型檔、校驗和、預覽圖）

可在 Actions 頁面下載建置產出進行測試。

## 資料

- `data/STMulti1.txt`、`data/STMulti2.txt`：一簡多繁的 80 字。
- `data/Chars_st.txt`、`data/s_effective_mapping.tsv`：-S 使用的簡繁對照表與由其推導的有效映射（說明見 `data/s_effective_mapping_README.md`）。
- `data/moe_4808/`：教育部常用字表。來源：[教育部語文成果入口網「常用字下載」（2025-09-16）](https://language.moe.gov.tw/material/info?m=9fe3ff5a-5a8c-4817-9e60-6337dd55a509)（ODS：<https://language.moe.gov.tw/uploads/files/17694982751710.ods>）；內容為民國 71 年 9 月 1 日公告《常用國字標準字體表》的 4,808 字。官方檔案 Unicode 欄與「常用字」欄有 1 處不一致（流水序 02149：U+6C69 汩 vs 汨），本專案以 Unicode 欄為準，詳見 `SOURCE.txt`。
- `data/w_multi_decision.tsv`：80 字逐字決定與理由。

## 未來工作（範圍外）

以下項目目前不在開發計畫中，列為未來可能改進方向：

1. **命名慣例重整**：評估字型家族命名結構，考慮是否調整為更符合跨平台慣例的模式（如分離 Regular/Bold 為 subfamily，或調整 -S/-W 為 typographic subfamily）。
2. **一簡多繁進階處理**：
   - 探索基於詞頻或語料庫的候選字優先順序（目前 -W 僅依教育部常用字表）
   - 研究 GSUB contextual substitution 的可行性與限制（字型層級詞組替換的技術邊界）
   - 評估與文本轉換工具（如 OpenCC）的整合建議文件
3. **字重與樣式擴充**：若上游芫荽未來新增 Bold、SemiBold 等字重，評估是否一併衍生對應的 -S/-W 變體。
4. **擴充 GSUB 相容性測試**：在 CI 中加入 HarfBuzz shaping 自動化測試，驗證詞組替換在不同環境的實際行為。

歡迎在 Issues 討論這些方向，但請注意本專案維護資源有限，優先處理現有功能的穩定性與文件完整性。

## 致謝

- [芫荽 Iansui](https://github.com/ButTaiwan/iansui)（But Ko 與 The Iansui Project Authors）。
- [Klee One](https://github.com/fontworks-fonts/Klee)（Fontworks / The Klee Project Authors）。
- 教育部語文成果入口網。

## Changzi-NotoReplace — Android Noto CJK 取代版

**[noto-replace/](noto-replace/)** 子專案提供完全取代 Android 系統內建 `NotoSansCJK-Regular.ttc` / `NotoSerifCJK-Regular.ttc` 的衍生字型。保留 Noto 的 5 面結構（0 JP、1 KR、2 SC、3 TC、4 HK）。**現行版本為 [v1.0.1-noto3](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto3)**：字形縮放並對齊 Noto 大小與垂直度量（CJK ×0.905 上移 24；拉丁 ×0.95 上移 10）；補字優先序為：**常字 → Klee One SemiBold（JP 面）→ 霞鶩文楷 KR（韓文）→ 霞鶩文楷 TC → 霞鶩文楷 SC → 全字庫正楷 Ext-B → Noto Sans CJK TC（備援）**。

**常字只有單一字體（宋體風格），不另分黑體與宋體。** 同時提供 Sans／Serif 兩個檔名，只是為了頂替 Android 的兩個系統字型檔；noto3 兩檔度量分別比照 Noto Sans／Serif。

提供三個版本（內部家族名各自獨立；Magisk 模組 ID 互斥）：
- **plain**：以 IansuiMOE-Regular 為底，保留簡體字形（無簡轉繁）；模組 ID `changzi_noto_cjk_plain`
- **-S**：以 Changzi-Regular-S 為底，簡體碼位連到繁體字形（有詞組轉換）；模組 ID `changzi_noto_cjk`
- **-W**：以 Changzi-Regular-W 為底，字碼覆蓋與 -S 相同；模組 ID `changzi_noto_cjk_w`

輸出：兩個系統檔名的 `.ttc`、Windows 單檔 `.ttf`／`.woff2`、Magisk/KernelSU 模組。詳見 **[noto-replace/README.md](noto-replace/README.md)**；校驗和見 [`noto-replace/SHA256SUMS.txt`](noto-replace/SHA256SUMS.txt)（含 noto3 現行與 noto2 舊版分區）。

**注意**：`.ttc` / `.zip` 檔案約數十 MB，發布為 GitHub Release assets，**不 commit 到 git**。建置需下載多個上游字型（Klee、霞鶩文楷、全字庫、Noto），請在本機執行；本專案無 CI 自動建置。

## 授權

SIL Open Font License 1.1，全文見 [OFL.txt](OFL.txt)，變更紀錄見 [FONTLOG.txt](FONTLOG.txt)。依 OFL，字型檔不得單獨販售；散布時須附 `OFL.txt`（字型內亦已寫入著作權與授權欄位）。

### OFL 授權原則說明

**上游著作權保留：**  
本專案為衍生字型（Modified Version），依 OFL 1.1 條款，必須在著作權聲明（Copyright notice, name table ID 0）中保留所有上游專案的著作權資訊：

- **Iansui（芫荽）** — `Copyright 2025 The Iansui Project Authors`
- **Klee One** — `Copyright 2020 The Klee Project Authors`
- **本專案** — `Copyright 2026 JackalZheng, modified version (derivative of Iansui)`

這些著作權聲明共同出現在字型檔的 name table ID 0 與授權文件中，確保各階段貢獻者的權利皆受 OFL 保障。

**Reserved Font Name（保留字型名稱）：**  
- **本專案不宣告 Reserved Font Name**，衍生者可自由使用「Changzi」「常字」名稱。
- **上游 Iansui 與 Klee**（依其目前公開的 OFL.txt）亦未宣告 Reserved Font Name，因此「Iansui」「芫荽」「Klee」等名稱在衍生時無 RFN 限制。
- **商標注意**：「Klee」是 Fontworks 的商標。雖無 RFN 限制，衍生專案仍應避免在宣傳中暗示與 Fontworks 的隸屬或背書關係（見 OFL 第 4 條）。

**衍生與再散布：**  
- 任何人可依 OFL 修改本字型並散布（Modified Version），但修改版本必須：
  1. 保留所有上游著作權聲明
  2. 保持 OFL 1.1 授權（不可改用其他授權）
  3. 不得單獨販售字型檔本身
- 字型可嵌入、捆綁於任何軟體（包括商業軟體）散布或販售，只要附上 OFL.txt 授權文件。

詳細條款與常見問答見 [OFL 官方網站](https://openfontlicense.org)。

**noto-replace 子專案授權補充：** 子專案使用的上游字型授權見 [`noto-replace/licenses/`](noto-replace/licenses/)；霞鶩文楷系列有保留字型名稱「霞鶩／LXGW」，本專案輸出字型不使用這些名稱，符合 OFL 要求。

## 舊檔

先前此 repo（原名 Iansuimonoplus-W）內的 Iansuimonoplus 系列（合併芫荽、霞鹜文楷 GB Lite、Anonymous Pro）與 Tampermonkey 腳本已不再維護，並已從 main 移除，仍可在 git 歷史查到。
