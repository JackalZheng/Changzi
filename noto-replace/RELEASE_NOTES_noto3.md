> ✅ **已在實機測試**：JackalZH 已在自己的 Android 手機實機測試 noto3，結果正常。Windows 版沒有另外實機測試。安裝前請先備份，並確認知道如何停用模組。

noto2 把行高拉高到 1326 仍不夠，在**固定行高的 App**（例如知乎動態摘要）上下行文字還是會黏在一起。noto3 改用另一種做法：**把字形大小與垂直位置比照 Android 原廠的 Noto Sans CJK，行高也與 Noto 完全相同**，所以用起來就跟原廠字型一樣，不會再擠在一起。字碼對應、GSUB 規則、三個版本與字型內部名稱都與 noto2 相同。建置腳本見 [`noto-replace/`](https://github.com/JackalZheng/Changzi/tree/main/noto-replace)。

![1.2em 行高對比](https://github.com/JackalZheng/Changzi/releases/download/v1.0.1-noto3/compare_lineheight_1.2em.png)

## 修改內容
- 參考 notofonts/noto-cjk：Sans 2.004 的 `NotoSansCJK.ttc`（TC 面）與 Serif 2.003 的 `NotoSerifCJK.ttc`。
- **全形／CJK 字形**（advance ≥ 900，或 U+2E80 以上與半形變體）：以字寬中心縮放 **0.905**，再上移 **24** 單位；advance 不變（維持 1em 等寬）。
- **拉丁等非全形字形**：縮放 **0.95**，上移 **10**（把原本低於基線約 11 單位的字底拉回基線），advance 也乘 0.95，比例間距維持不變。
- GPOS 的 kern、mark／mkmk 錨點、單字調整、GDEF 連字插入點、vmtx（垂直原點 880，與 Noto 的 VORG 相同）同步換算；BASE 表直接採用 Noto 的。
- **垂直度量與 Noto CJK 相同**：
  - Sans 檔：hhea `1160 / -288 / 0`、sTypo `880 / -120 / 0`、usWin `1160 / 288`
  - Serif 檔：hhea `1151 / -286 / 0`、sTypo `880 / -120 / 0`、usWin `1151 / 286`
  - Windows TTF／woff2 採用 Sans 的數值；vhea `500 / -500 / 0`
  - 跟 Noto 一樣**不開** `USE_TYPO_METRICS`（fsSelection 只設 REGULAR）。
- 模組 ID 不變，版本 `1.0.1-noto3`（versionCode 10103），可直接覆蓋安裝 noto2 的同一版本模組。

## 三個版本
| 版本 | 說明 | 英文家族名 | 中文家族名 | 模組 ID |
|---|---|---|---|---|
| plain | 不簡轉繁，保留簡體字形 | Changzi Plain CJK | 常字 plain CJK | `changzi_noto_cjk_plain` |
| -S | 簡轉繁 | Changzi-S CJK | 常字-S CJK | `changzi_noto_cjk` |
| -W | 字碼覆蓋與 -S 相同 | Changzi-W CJK | 常字-W CJK | `changzi_noto_cjk_w` |

常字只有單一字體（宋體風格）。`NotoSansCJK-Regular` 與 `NotoSerifCJK-Regular` 兩個 TTC 都是同一套常字，只是分別頂替 Android 系統的兩個預設字型檔名；noto3 兩檔的垂直度量各自比照 Noto Sans／Serif，所以兩檔內容不完全相同。

## 檔案
| 檔案 | 說明 |
|---|---|
| `Changzi-CJK-NotoReplace-module-plain-v1.0.1-noto3.zip` | **plain 版** Magisk／KernelSU 模組 |
| `Changzi-CJK-NotoReplace-module-v1.0.1-noto3.zip` | **-S 版** 模組 |
| `Changzi-CJK-NotoReplace-module-W-v1.0.1-noto3.zip` | **-W 版** 模組 |
| `NotoSansCJK-Regular-plain.ttc`、`NotoSerifCJK-Regular-plain.ttc` | plain 版字型集 |
| `NotoSansCJK-Regular-S.ttc`、`NotoSerifCJK-Regular-S.ttc` | -S 版字型集 |
| `NotoSansCJK-Regular-W.ttc`、`NotoSerifCJK-Regular-W.ttc` | -W 版字型集 |
| `Changzi-Plain-CJK-TC-Win.ttf`／`Changzi-S-CJK-TC-Win.ttf`／`Changzi-W-CJK-TC-Win.ttf` | Windows 用（家族名「… CJK TC」／「… CJK 繁」） |
| `Changzi-Plain-CJK-TC-Win.woff2`／`Changzi-S-CJK-TC-Win.woff2`／`Changzi-W-CJK-TC-Win.woff2` | 網頁／UserScript 用（同版 Windows TTF 的 WOFF2） |
| `compare_lineheight_1.2em.png` | 1.2em 行高排版對比圖 |
| `SHA256SUMS.txt` | 15 個字型／模組檔案的 SHA-256 |

手動安裝 .ttc 時，請把 `-S`／`-W`／`-plain` 後綴去掉，改回原名 `NotoSansCJK-Regular.ttc`／`NotoSerifCJK-Regular.ttc`（模組 zip 內已是系統檔名）。

## 驗證
- 所有 TTC 字面、Windows TTF 與 woff2 都通過 OTS 檢查。
- 五個字面的字碼對應完全相同；Big5、GBK、GB2312、JIS X 0208／0213、KS X 1001、HKSCS 字集全部覆蓋。
- TC 面漢字墨跡中位數：Noto 高 900／寬 901，noto3 高 890／寬 912（noto2 為 983／1007）。

## 安裝
- **Android**：安裝與還原方式同 [v1.0.1-noto1](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto1)。plain、-S、-W 三個模組互斥，裝之前請先移除其他版本並重開機；同版本可直接從 noto2 覆蓋更新。
- **Windows**：家族名與 noto2 相同，請先解除安裝舊版常字字型、清字型快取並重開機，再「為所有使用者安裝」新檔、重開機。
- **網頁／UserScript**：`.woff2` 可用 `@font-face` 的 `url()` 載入，或作為本機未安裝字型時的備援。

## 限制
只有一種字重；手機主題字型會優先。

製作：JackalZH。授權：SIL OFL 1.1（全字庫正楷體為 OGDL-TW 1.0／OFL 1.1），各上游授權全文見 `noto-replace/licenses/`。
