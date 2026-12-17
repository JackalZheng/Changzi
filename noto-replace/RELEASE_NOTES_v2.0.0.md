> ⚠️ **尚未在實機測試**：這一版只在電腦上用 HarfBuzz 排版引擎與 OTS 檢查過，手機和 Windows 都還沒有實際安裝試用。安裝前請先備份，並確認知道如何停用模組。

以 [v1.0.1-noto3-moe](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto3-moe) 為底（內部代號 noto3-moe-b3），只改一件事：**筆畫加粗，補回 noto3 縮小造成的變細**。字形大小、行高、字碼對應、簡轉繁詞組、彎引號、JP 字面與字型內部家族名都和 noto3-moe 相同。

## 筆畫加粗 +3
- noto3 把 CJK 字形縮成 0.905 倍，筆畫跟著變細約 10%。這一版把輪廓**往外擴**：CJK 每側 +3 單位（筆畫寬 +6），西文等非全形字每側 +1.5。
- **逐字回退**：如果 +3 會讓字的封閉空間被填滿、筆畫黏在一起，或最小的封閉空間縮到原本的 30% 以下，就依序退到 +2.5、+2、+1.5、+1，都不行就保留原字形。加粗後的筆畫面積必須不小於原本、且不超過原本的 2.5 倍。
- 例如 覌（U+898C）、煴（U+7174）因面積檢查退到 +1。
- -S／-W 的 CJK 字形統計：

| 加粗量 | 字數 |
|---|---:|
| +3 | 47,756 |
| +2.5 | 2,428 |
| +2 | 2,418 |
| +1.5 | 1,960 |
| +1 | 1,693 |
| 不加粗 | 1,457 |

- 平均筆畫粗細：noto3-moe 65.9 → **v2.0.0 71.9**（原版常字 73.0、Noto Sans CJK 79.7）。
- 字寬（advance）、垂直原點、字碼對應、GSUB 都不變，所以排版和換行位置和 noto3-moe 一樣。

## 版本號
- 字型版本改成 `Version 2.000`（head fontRevision 2.000）。
- -S 模組 ID 不變（`changzi_noto_cjk`），版本 `2.0.0`，versionCode **20000**，可以直接覆蓋安裝 -S 的 noto3／noto3-moe 模組。若裝著 -W 或 plain 模組，請先移除並重開機（模組互斥）。

## 檔案
| 檔案 | 說明 |
|---|---|
| `Changzi-CJK-NotoReplace-module-v2.0.0.zip` | **-S 版** Magisk／KernelSU 模組 |
| `Changzi-Plain-CJK-TC-Win-v2.0.0.ttf` | plain 版，Windows 用 |
| `Changzi-S-CJK-TC-Win-v2.0.0.ttf` | -S 版，Windows 用 |
| `Changzi-W-CJK-TC-Win-v2.0.0.ttf` | -W 版，Windows 用 |
| `Changzi-S-CJK-TC-Win-v2.0.0.woff2` | -S 版，網頁／UserScript 用 |
| `SHA256SUMS.txt` | 上面 5 個檔案的 SHA-256 |

## 安裝
- 手機：在 Magisk／KernelSU 安裝模組後重開機；要還原就移除模組再重開機。
- Windows：家族名和 noto3 相同。請先解除安裝舊版、清字型快取並重開機，再安裝新檔。

## 驗證
- 3 個 Windows TTF、woff2 與模組內的 TTC 都通過 OTS 檢查；模組 zip 解壓測試無誤。
- 每個檔案都用 HarfBuzz 和 noto3-moe 對照：字寬、垂直原點、字碼對應都沒變；后面→後面、柜台→櫃檯、台风→颱風、桥梁→橋樑、举荐征辟→舉薦征辟、一目了然→一目瞭然（-S、-W），了解、软件不變；‘ ’ “ ” 仍是獨立全形字形（寬 1000）；模組 TTC 的 JP 字面「面会」不變。
- 除了字形輪廓、度量相關表和版本字串，其他表都和 noto3-moe 相同。

## SHA-256
```
17df5252ec6920c3e64dc6ba0f99e331e32f91eebeb42f78903e3430ff993b74  Changzi-Plain-CJK-TC-Win-v2.0.0.ttf
4a9ea440db5f304006595e1491528a8d840d4be03b9d8c81c2a8f2080ab57073  Changzi-S-CJK-TC-Win-v2.0.0.ttf
522c80df65ee500ed79d00767253554c8e81a0a9e888cfa08ccb23c818bd8368  Changzi-W-CJK-TC-Win-v2.0.0.ttf
c91cac335ea3874547d924fa31e1f46e31cde89619cfebce5758a5b3715577f9  Changzi-S-CJK-TC-Win-v2.0.0.woff2
abd17d2f8e4f3006389052bd78ad09ef5e41df83b9f1ea41f56f2f593aff4b16  Changzi-CJK-NotoReplace-module-v2.0.0.zip
```

製作：JackalZH。授權：SIL OFL 1.1（全字庫正楷體為 OGDL-TW 1.0／OFL 1.1），各上游授權全文見 `noto-replace/licenses/`。
