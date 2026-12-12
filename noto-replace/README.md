# 常字 CJK — Android Noto CJK 取代版

**Changzi-NotoReplace** 是以常字（Changzi）為基底、完全取代 Android 系統內建 `NotoSansCJK-Regular.ttc` / `NotoSerifCJK-Regular.ttc` 的衍生字型專案。保留 Noto 的 5 面結構（0 JP、1 KR、2 SC、3 TC、4 HK）；行高改採 Option 1A（與上游 IansuiMOE／Changzi-S 一致的 `1044/-282`），補字優先序為：**常字 → Klee One SemiBold（JP 面日文假名）→ 霞鶩文楷 KR（韓文）→ 霞鶩文楷 TC → 霞鶩文楷 SC → 全字庫正楷 Ext-B → Noto Sans CJK TC（最後備援）**。

## 關於「黑體／宋體」的說明

**常字只有單一字體（宋體風格），不另分黑體與宋體。** 本版提供 `NotoSansCJK-Regular` 與 `NotoSerifCJK-Regular` 兩個 TTC，只是為了同時頂替 Android 系統裡對應的兩個預設字型檔名；兩個檔案裡是同一套常字，字型內部名稱也相同（不再有 Serif／宋 的區分）。

## 三個版本

常字目標分 **plain、-S、-W** 三個版本，字型內部名稱（TTC 與 Windows TTF）各自獨立，不會互相覆蓋或混用快取：

| 版本 | 底本 | 簡體碼位處理 | 英文家族名 | 中文家族名 | PostScript 名（TC 面） | Magisk 模組 ID |
|------|------|-------------|-----------|-----------|----------------------|---------------|
| **plain** | IansuiMOE-Regular.ttf | 保留簡體字形；無詞組轉換 | Changzi Plain CJK | 常字 plain CJK | ChangziPlainCJKTC-Regular | `changzi_noto_cjk_plain` |
| **-S** | Changzi-Regular-S.ttf | 簡體碼位連到繁體字形（一簡多繁 80 字保留簡體）；有「台風→颱風」詞組規則 | Changzi-S CJK | 常字-S CJK | ChangziSCJKTC-Regular | `changzi_noto_cjk` |
| **-W** | Changzi-Regular-W.ttf | 字碼覆蓋與 -S 相同；排版驗證中簡轉繁行為與 -S 一致 | Changzi-W CJK | 常字-W CJK | ChangziWCJKTC-Regular | `changzi_noto_cjk_w` |

TTC 內五個面的名稱為「家族名＋面別」：JP 日／KR 韓／SC 簡／TC 繁／HK 港，例如「常字-W CJK 繁」；Windows TTF 只有 TC 面（家族名「… CJK TC」／「… CJK 繁」）。

三個版本的模組 **互斥**，安裝時會檢測其他版本是否已安裝。

## 輸出檔案

建置後產生：

- `NotoSansCJK-Regular.ttc` / `NotoSerifCJK-Regular.ttc`（5 面，行高 1044/-282，Option 1A；兩檔內容與內部名稱相同）
- `windows/Changzi-{Plain|S|W}-CJK-TC-Win.ttf`（單檔 TTF，Windows 用；三版本家族名不同以避免 GDI 快取衝突）
- `windows/Changzi-{Plain|S|W}-CJK-TC-Win.woff2`（網頁／UserScript 用；與同版 Windows TTF 內容相同，僅壓縮格式不同）
  - `Changzi-Plain-CJK-TC-Win.woff2`（家族名 `Changzi Plain CJK TC`）
  - `Changzi-S-CJK-TC-Win.woff2`（家族名 `Changzi-S CJK TC`）
  - `Changzi-W-CJK-TC-Win.woff2`（家族名 `Changzi-W CJK TC`）
- Magisk / KernelSU 模組（`--magisk-module` 時生成）：
  - `Changzi-CJK-NotoReplace-module-plain-v1.0.1-noto2.zip`（`changzi_noto_cjk_plain`）
  - `Changzi-CJK-NotoReplace-module-v1.0.1-noto2.zip`（`changzi_noto_cjk`）
  - `Changzi-CJK-NotoReplace-module-W-v1.0.1-noto2.zip`（`changzi_noto_cjk_w`）

發佈於 GitHub Release `v1.0.1-noto2` 的完整資產校驗和（含上述 15 個檔案）見 [`SHA256SUMS.txt`](SHA256SUMS.txt)。

## 建置需求

### Python 環境

```bash
pip install -r requirements.txt
# 等同：pip install "fonttools[woff]" brotli Pillow
```

可選（用於驗證與樣張渲染）：
```bash
pip install ots-python uharfbuzz
```

### 源字型

建置腳本需要以下字型檔案（放在 `--src-dir` 目錄中）：

#### 必需（依版本）
- **-S**：`Changzi-Regular-S.ttf`（[Changzi Releases](https://github.com/JackalZheng/Changzi/releases)）
- **-W**：`Changzi-Regular-W.ttf`（同上）
- **plain**：`IansuiMOE-Regular.ttf`（Changzi-S 轉換前的未簡轉繁版本；未公開發布，請聯繫專案維護者）＋ `Changzi-Regular-S.ttf`（用於 vmtx 度量正規化）

#### 補字用源字型（三版本共用）

| 字型 | 用途 | 授權 | 下載 |
|------|------|------|------|
| `LXGWWenKai-Regular.ttf` | 簡體中文補字 | OFL 1.1（保留名稱「霞鶩/LXGW」） | [霞鶩文楷](https://github.com/lxgw/LxgwWenKai) |
| `LXGWWenKaiTC-Regular.ttf` | 繁體中文補字 | OFL 1.1（保留名稱） | [霞鶩文楷 TC](https://github.com/lxgw/LxgwWenkaiTC) |
| `LXGWWenKaiKR-Regular.ttf` | 韓文諺文 | OFL 1.1（保留名稱） | [霞鶩文楷 KR](https://github.com/lxgw/LxgwWenkaiKR) |
| `KleeOne-SemiBold.ttf` | JP 面日文漢字與假名 | OFL 1.1 | [Klee One](https://github.com/fontworks-fonts/Klee) |
| `TW-Kai-Ext-B-98_1.ttf` | CJK Ext-B 罕用字 | OGDL-TW 1.0 / OFL 1.1 | [全字庫正楷體](https://data.gov.tw/dataset/5961) |
| `NotoSansCJKtc-Regular.ttf` | 最後備援補字 | OFL 1.1 | [Noto Sans CJK](https://github.com/notofonts/noto-cjk) |

**授權注意**：霞鶩文楷系列有保留字型名稱「霞鶩／LXGW」，本專案輸出字型不使用這些名稱（家族名為 `Changzi Plain CJK`／`Changzi-S CJK`／`Changzi-W CJK`），符合 OFL 要求。

### 預先計算的資料檔

以下檔案放在 `--work-dir`（預設 `work/`）：

- `target_cps.json`：Noto CJK 的所有碼位集合（由 `analyze_sources.py` 生成）
- `fill_plan.json`：補字方案，列出每個缺字該用哪個源字型填補（由 `plan_fill.py` 生成）
- `klee_jp_cps.json`：JP 面要用 Klee One 覆蓋的碼位清單（由 `klee_diff.py` 生成）

**這些檔案已包含在專案中**（`scripts/` 目錄的預先計算版本）；若要重新生成，請依序執行：

```bash
# 1. 分析 Noto CJK 與常字的差異，產生 target_cps.json
python scripts/analyze_sources.py

# 2. 計算補字方案（需要 target_cps.json 與所有源字型）
python scripts/plan_fill.py

# 3. 產生 JP 面 Klee 覆蓋清單（比對 Klee 與 Noto 的日文字形差異）
python scripts/klee_diff.py
```

## 建置步驟

### 1. 準備源字型

下載上述所有必需字型，放入一個目錄（例如 `fonts/`）。

### 2. 執行建置腳本

```bash
# -S 版本
python scripts/build_changzi_noto.py \
    --variant S \
    --src-dir fonts \
    --work-dir work \
    --out-dir output \
    --magisk-module

# -W 版本
python scripts/build_changzi_noto.py \
    --variant W \
    --src-dir fonts \
    --work-dir work \
    --out-dir output \
    --magisk-module

# plain 版本
python scripts/build_changzi_noto.py \
    --variant plain \
    --src-dir fonts \
    --work-dir work \
    --out-dir output \
    --magisk-module
```

參數說明：
- `--variant`：`S`、`W` 或 `plain`
- `--src-dir`：源字型目錄
- `--work-dir`：工作目錄（放 `fill_plan.json` 等）
- `--out-dir`：輸出目錄
- `--magisk-module`：同時建立 Magisk 模組 zip

### 3. 驗證與樣張（可選）

```bash
# 驗證字型檔案完整性、Option 1A 度量、內部名稱、OTS 與 shaping
# 依建置底稿設定 CZ_BASE（plain=IansuiMOE-Regular，-S=Changzi-Regular-S，-W=Changzi-Regular-W）
CZ_BASE=Changzi-Regular-S python scripts/verify.py output

# 渲染對照樣張（需要原 Noto CJK 在 phone/ 目錄）
python scripts/render_samples.py output
```

## 安裝

### 網頁／UserScript

`.woff2` 與同版 Windows TTF 內容相同（只是壓縮格式），可用 `@font-face` 的 `url()` 載入，或作為本機未安裝字型時的備援；已通過 OTS 檢查。例如：

```css
@font-face {
  font-family: "Changzi-S CJK TC";
  src: url("Changzi-S-CJK-TC-Win.woff2") format("woff2");
  font-weight: normal;
  font-style: normal;
}
```

### Android（Magisk / KernelSU 模組）

**前置準備**：
1. 確認可進入安全模式（開機時連按音量下鍵）
2. 備份目前的 boot 映像檔

**安裝步驟**：
1. KernelSU 管理器 → 模組 → 從本機安裝
2. 選擇對應版本的 `Changzi-CJK-NotoReplace-module-*.zip`
3. 重新開機
4. 檢查：設定、瀏覽器、閱讀 App；測試韓文／日文頁面；粗體中文

**還原**：
- 正常：KernelSU → 模組 → 移除 → 重新開機
- 開機失敗：進入安全模式（模組全停用）後移除
- 或 adb shell：`su -c 'touch /data/adb/modules/changzi_noto_cjk/remove'` 再重開（依實際模組 ID 替換）
- 最後手段：recovery 刪除 `/data/adb/modules/changzi_noto_cjk*`

**注意**：
- 三個版本的模組 ID 互斥（`changzi_noto_cjk`／`changzi_noto_cjk_w`／`changzi_noto_cjk_plain`），安裝時會檢測衝突；換版前請先移除其他版本並重開機
- 只替換 `.ttc` 檔，**不修改** `fonts.xml`（系統設定檔）
- 手動安裝 `.ttc` 時，請把 `-S`／`-W`／`-plain` 後綴去掉，改回原名 `NotoSansCJK-Regular.ttc`／`NotoSerifCJK-Regular.ttc`（模組 zip 內已是系統檔名）
- **尚未在實際裝置上測試**：字型檔案已通過 OTS／fontTools／HarfBuzz 驗證，並在 Windows 上進行 GDI 探測測試，但**未**在任何 Android 裝置或模擬器上安裝測試。請自行承擔風險，並務必備份 boot。

### Windows

**步驟**：

1. noMeiryoUI 先套回原字型（如 Microsoft JhengHei UI），登出再登入
2. 設定 → 個人化 → 字型，解除安裝舊版常字字型
3. **清除字型快取**（系統管理員 PowerShell）：
   ```powershell
   Stop-Service FontCache -Force
   Stop-Service FontCache3.0.0.0 -Force -ErrorAction SilentlyContinue
   Remove-Item C:\Windows\ServiceProfiles\LocalService\AppData\Local\FontCache\* -Force -ErrorAction SilentlyContinue
   Remove-Item C:\Windows\System32\FNTCACHE.DAT -Force -ErrorAction SilentlyContinue
   ```
   然後**重新開機**
4. 安裝對應版本：`windows/Changzi-Plain-CJK-TC-Win.ttf`／`Changzi-S-CJK-TC-Win.ttf`／`Changzi-W-CJK-TC-Win.ttf`（右鍵 → 為所有使用者安裝）
5. **再次重新開機**
6. noMeiryoUI 選對應家族名，例如「常字 plain CJK 繁」（`Changzi Plain CJK TC`）／「常字-S CJK 繁」／「常字-W CJK 繁」→ 套用 → 登出再登入

**為何要清快取**：Windows GDI 字型快取會依家族名索引；若版本共用相同家族名但字形順序不同，可能混用兩者的字形編號。現在三版本有**各自唯一的家族名與 nameID 3**，可同時安裝，但 noMeiryoUI 一次只選一個；仍建議清快取以防殘留。

**還原**：noMeiryoUI 選回原字型 → 登出入 → 設定 → 字型解除安裝。

## 樣張

請見 `samples/` 目錄：

- `01_zh-Hant_TC_face3.png`：繁體中文（TC 面）
- `02_zh-Hans_SC_face2.png`：簡體中文（SC 面；-S／-W 顯示繁體字形，plain 保留簡體）
- `03_ja_JP_face0_Klee.png`：日本語（JP 面，漢字與假名改用 Klee One SemiBold）
- `04_ko_KR_face1_LXGW-KR.png`：한국어（KR 面，諺文改用霞鶩文楷 KR）
- `05_symbols.png`：符號（帶圈數字、CJK 相容、箭頭等）
- `06_extB.png`：CJK Ext B 罕用字（香港字、全字庫補字）
- `07_vertical.png`：直排對照（左 Noto、右新檔）
- `08_serif_TC.png`：`NotoSerifCJK` 檔名取代版（與 Sans 檔同為常字單一字體）
- `09_fill_sources_size_check.png`：補字來源大小對齊測試

## 授權

SIL Open Font License 1.1，全文見 [`licenses/`](licenses/) 目錄。本專案包含以下上游字型：

- **常字 Changzi**（OFL 1.1，衍生自芫荽 Iansui）
- **芫荽 Iansui**（OFL 1.1）
- **Klee One**（Fontworks，OFL 1.1）
- **霞鶩文楷 LXGW WenKai**（OFL 1.1，保留名稱「霞鶩／LXGW」）
- **霞鶩文楷 TC**（OFL 1.1，保留名稱）
- **霞鶩文楷 KR**（OFL 1.1，保留名稱）
- **全字庫正楷體 TW-Kai**（國家發展委員會，OGDL-TW 1.0 / OFL 1.1）
- **Noto Sans CJK**（Adobe / Google，OFL 1.1）

依 OFL 要求：
- 字型檔不得單獨販售
- 散布時須附授權文字（已寫入字型檔 name table）
- 本專案**不宣告 Reserved Font Name**；上游芫荽與 Klee 也都沒有宣告
- 霞鶩文楷系列有保留名稱「霞鶩／LXGW」，本專案輸出字型不使用這些名稱

## 限制與已知問題

1. **尚未在實際裝置上測試**：字型檔案已通過 OTS（OpenType Sanitizer）、fontTools 完整性檢查與 HarfBuzz 渲染測試，並在 Windows 上進行 GDI 探測測試，但**尚未在任何 Android 裝置或模擬器上安裝測試**。實際裝置相容性未知；安裝前請務必備份並了解還原步驟。
2. **韓文與日文字形**：來自其他字型（霞鶩文楷 KR、Klee One），並非常字原生字形。
3. **plain 版本來源**：`IansuiMOE-Regular.ttf` 未公開發布，僅用於生成 plain 版本的預建置檔（Release assets）。
4. **Windows 字型快取**：雖已改用各自唯一家族名，仍建議清除快取以防混用舊版。
5. **檔案大小**：每個輸出 `.ttc` 約 **34 MB**（34.3–34.5 MB），Windows `.ttf` 約 34 MB，對應 `.woff2` 約 12–13 MB，Magisk 模組 `.zip` 約 68 MB（含兩個系統檔名的 TTC，內容相同）。
6. **CI／自動建置**：因檔案大小與需下載多個上游字型（總計 100+ MB），本專案**不在 CI 中建置字型**。建置請在本機執行；產出 `.ttc`／`.ttf`／`.woff2`／`.zip` 發布為 Release assets，**不 commit 到 git**。Python 腳本的語法檢查已納入 CI。

## 技術細節

### 字形補充邏輯（`plan_fill.py`）

1. **韓文優先**：U+1100–U+11FF、U+3130–U+318F、U+A960–U+A97F、U+AC00–U+D7FF、U+FFA0–U+FFDC 等韓文區塊 → `LXGWWenKaiKR-Regular` 優先
2. **Ext-B**：U+20000–U+2A6DF → 加入 `TW-Kai-Ext-B-98_1`
3. **相容漢字別名**：U+F900–U+FAFF、U+2F800–U+2FA1F → 嘗試 NFD 正規化，若有對應 Unicode 統一碼位則建立 alias
4. **最後備援**：`NotoSansCJKtc-Regular`

### JP 面特別處理（`build_changzi_noto.py`）

- 從 `klee_jp_cps.json` 讀取要用 Klee One SemiBold 覆蓋的日文碼位
- 導入 Klee 的 GSUB／GPOS 規則（`vert`、`vkna`、`hkna`、`ruby`、`hwid`、`fwid`、`pwid`、`halt`、`palt` 等）
- 遞迴導入規則中的替代字形（確保直排、半形等變體完整）
- Klee 字形縮放 1.10 倍，GPOS 值同步放大

### 度量與行高（Option 1A）

為避免 Android 上採 `sTypo` 算行高的 App（例如知乎資訊流預覽）因 CJK 字形高度超過舊的 1.0 em typo 框而垂直重疊，兩個系統檔名的 TTC 與 Windows TTF 皆統一為上游 IansuiMOE／Changzi-S 行高，並開啟 `USE_TYPO_METRICS`：

- **水平度量**：hhea ascent 1044, descent -282, lineGap 0；OS/2 sTypo 1044/-282/0；usWin 1044/282
- **fsSelection**：`0x00c0`（`REGULAR | USE_TYPO_METRICS`；`OS/2.version >= 4`）
- **垂直度量**：vhea ascent 500, descent -500, lineGap 0
- **常字垂直原點**：固定 800（tsb + yMax），補字來源會重新計算以對齊此值
- **Magisk 模組版本**：`v1.0.1-noto2`（`versionCode=10102`）

## 相關專案

- 主專案：[Changzi 常字](https://github.com/JackalZheng/Changzi)
- 上游：[芫荽 Iansui](https://github.com/ButTaiwan/iansui)、[Klee One](https://github.com/fontworks-fonts/Klee)、[霞鶩文楷](https://github.com/lxgw/LxgwWenKai)

## 致謝

- [芫荽 Iansui](https://github.com/ButTaiwan/iansui)（But Ko 與 The Iansui Project Authors）
- [Klee One](https://github.com/fontworks-fonts/Klee)（Fontworks / The Klee Project Authors）
- [霞鶩文楷](https://github.com/lxgw/LxgwWenKai)（LXGW / The LXGW WenKai Project Authors）
- [全字庫正楷體](https://data.gov.tw/dataset/5961)（國家發展委員會）
- [Noto Sans CJK](https://github.com/notofonts/noto-cjk)（Adobe / Google）

---

**專案維護者**：JackalZheng  
**最後更新**：2026-12-12
