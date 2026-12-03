# Changzi 常字

以[芫荽（Iansui）](https://github.com/ButTaiwan/iansui)為基礎、依教育部《常用國字標準字體表》處理一簡多繁的衍生字型。

> **非官方聲明**：本專案是個人維護的衍生版本（modified version），與芫荽專案（The Iansui Project Authors）、Fontworks（Klee）及教育部皆無隸屬或背書關係。「Klee」是 Fontworks 的商標。

字型授權為 [SIL Open Font License 1.1](OFL.txt)。**本專案不宣告 Reserved Font Name**；上游芫荽（現行版）與 Klee 的 OFL 也都沒有宣告。字型檔不放在 git 內，請到 [Releases](https://github.com/JackalZheng/Changzi/releases) 下載。

## 字型

| 家族名（英） | 家族名（中） | PostScript 名 | Release 檔名 |
|---|---|---|---|
| Changzi S | 常字-S | Changzi-Regular-S | `Changzi-Regular-S.ttf` |
| Changzi W | 常字-W | Changzi-Regular-W | `Changzi-Regular-W.ttf` |
| Changzi Mono S | 常字等寬-S | ChangziMono-Regular-S | `Changzi-Mono-Regular-S.ttf` |
| Changzi Mono W | 常字等寬-W | ChangziMono-Regular-W | `Changzi-Mono-Regular-W.ttf` |

簡體語系（0x0804／0x1004）的中文名與繁體相同，皆為「常字等寬-S／-W」。

## -S 與 -W 的規則

- **-S**：逐字把簡體碼位連到繁體字形。**一簡多繁的 80 個字**（`data/STMulti1.txt`、`data/STMulti2.txt`）保留簡體，不替換。另有「台」詞組 GSUB：台風→颱風、櫃檯 等，依詞組上下文換成颱／檯。
- **-W**：在 -S 的基礎上，對那 80 個字，若候選繁體中**恰好只有一個**屬於教育部 4,808 常用字，就把簡體碼位連到該繁體字形（只改 cmap，字形輪廓不動）。候選中沒有常用字、或有兩個以上常用字的，維持簡體。
  - 人工決定（`data/w_overrides.json`）：**荐→薦**（薦不在 4,808，仍依決定替換）；**涂** 保留（不改塗）；**苧、跖** 維持原字；**台** 維持原字，由 GSUB 依詞組處理。
- 除 cmap 與 name 外，-S 與 -W 的 GSUB／GPOS／glyf／度量等表位元組相同（`scripts/compare_tables.py` 可驗證）。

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

## 建置

需求：Python 3、`fonttools`、`Pillow`。

```
python3 scripts/build_changzi.py \
    --s-regular <-S Regular 字型> --s-mono <-S Mono 字型> --out-dir fonts_out
```

- 輸入的 -S 字型可以是 Release 的 `Changzi-*-S.ttf`（或改名前的 `IansuiMOE-*-S.ttf`），腳本會依 `scripts/naming.json` 重寫 name table 的 0／1／3／4／6／13／14 號。
- 輸出 4 個 TTF、`w_multi_decision.tsv` 與預覽圖，並自動驗證：名稱不含保留詞、-S 與輸入除 name 外位元組相同、-W 與 -S 除 cmap／name 外位元組相同、24 個替換都正確連結。
- 改字型名、著作權或授權欄位只需改 `scripts/naming.json`。人工決定改 `data/w_overrides.json`。
- 本專案**沒有收錄**把芫荽轉成 -S 的 FontForge 轉換流程（來源與授權另計），所以 -S 字型請直接取用 Release 檔。

## 資料

- `data/STMulti1.txt`、`data/STMulti2.txt`：一簡多繁的 80 字。
- `data/Chars_st.txt`、`data/s_effective_mapping.tsv`：-S 使用的簡繁對照表與由其推導的有效映射（說明見 `data/s_effective_mapping_README.md`）。
- `data/moe_4808/`：教育部常用字表。來源：[教育部語文成果入口網「常用字下載」（2025-09-16）](https://language.moe.gov.tw/material/info?m=9fe3ff5a-5a8c-4817-9e60-6337dd55a509)（ODS：<https://language.moe.gov.tw/uploads/files/17694982751710.ods>）；內容為民國 71 年 9 月 1 日公告《常用國字標準字體表》的 4,808 字。官方檔案 Unicode 欄與「常用字」欄有 1 處不一致（流水序 02149：U+6C69 汩 vs 汨），本專案以 Unicode 欄為準，詳見 `SOURCE.txt`。
- `data/w_multi_decision.tsv`：80 字逐字決定與理由。

## 致謝

- [芫荽 Iansui](https://github.com/ButTaiwan/iansui)（But Ko 與 The Iansui Project Authors）。
- [Klee One](https://github.com/fontworks-fonts/Klee)（Fontworks / The Klee Project Authors）。
- 教育部語文成果入口網。

## 授權

SIL Open Font License 1.1，全文見 [OFL.txt](OFL.txt)，變更紀錄見 [FONTLOG.txt](FONTLOG.txt)。依 OFL，字型檔不得單獨販售；散布時須附 `OFL.txt`（字型內亦已寫入著作權與授權欄位）。

## 舊檔

先前此 repo（原名 Iansuimonoplus-W）內的 Iansuimonoplus 系列（合併芫荽、霞鹜文楷 GB Lite、Anonymous Pro）與 Tampermonkey 腳本已不再維護，並已從 main 移除，仍可在 git 歷史查到。
