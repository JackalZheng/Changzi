# 常字 CJK — Android Noto CJK 取代版

**Changzi-NotoReplace** 是以常字（Changzi）為基底、完全取代 Android 系統內建 `NotoSansCJK-Regular.ttc` / `NotoSerifCJK-Regular.ttc` 的衍生字型專案。保留 Noto 的 5 面結構（0 JP、1 KR、2 SC、3 TC、4 HK）。

**現行版本為 [v2.0.0](https://github.com/JackalZheng/Changzi/releases/tag/v2.0.0)**（以 noto3-moe 為底、筆畫加粗 +3）。noto3 的基本做法：字形大小與垂直位置比照 Android 原廠 Noto Sans CJK，垂直度量與被取代的 Noto 檔一致。補字優先序為：**常字 → Klee One SemiBold（JP 面日文假名）→ 霞鶩文楷 KR（韓文）→ 霞鶩文楷 TC → 霞鶩文楷 SC → 全字庫正楷 Ext-B → Noto Sans CJK TC（最後備援）**。

> ✅ **實機測試**：JackalZH 已在自己的 Android 手機實機測試 noto3，結果正常。Windows 版沒有另外實機測試。安裝前請先備份，並確認知道如何停用模組。

## v2.0.0 相對於 noto3-moe 改了什麼

> ⚠️ **v2.0.0 尚未在實機測試**：只在電腦上用 HarfBuzz 與 OTS 檢查過。上面的實機測試結果是 noto3 的。

noto3 把 CJK 字形縮成 0.905 倍，筆畫跟著變細約 10%。v2.0.0（內部代號 noto3-moe-b3）把輪廓往外擴，補回粗細：

| 項目 | noto3-moe | v2.0.0 |
|------|-----------|--------|
| CJK 筆畫 | 縮放後原樣 | 每側 **+3** 單位（筆畫寬 +6） |
| 西文等非全形 | 縮放後原樣 | 每側 **+1.5** |
| 逐字回退 | — | +3 會封住空間、黏筆畫、最小空間 <30%，或面積 <原本／>2.5 倍時，依序退到 2.5、2、1.5、1、0 |
| 平均筆畫粗細 | 65.9 | **71.9**（原版常字 73.0、Noto 79.7） |
| 字型版本 | Version 1.013 | **Version 2.000** |
| 模組版本 | `1.0.1-noto3-moe`／versionCode 10104 | `2.0.0`（`-W`、`-plain`）／versionCode **20000** |

-S／-W 的 CJK 字形：+3 47,756、+2.5 2,428、+2 2,418、+1.5 1,960、+1 1,693、不加粗 1,457（例如 覌 U+898C、煴 U+7174 因面積檢查退到 +1）。字寬、垂直原點、字碼對應、GSUB（簡轉繁詞組）、彎引號、JP 字面都和 noto3-moe 相同。發佈說明見 [`RELEASE_NOTES_v2.0.0.md`](RELEASE_NOTES_v2.0.0.md)。

## 關於「黑體／宋體」的說明

**常字只有單一字體（宋體風格），不另分黑體與宋體。** 本版提供 `NotoSansCJK-Regular` 與 `NotoSerifCJK-Regular` 兩個 TTC，只是為了同時頂替 Android 系統裡對應的兩個預設字型檔名。noto3 兩檔的垂直度量各自比照 Noto Sans／Serif，所以兩檔內容不完全相同；字型內部名稱仍不區分 Serif／宋。

## noto3 相對於 noto2 改了什麼

noto2 把行高拉高到 Option 1A（`1044/-282`）仍不夠，在**固定行高的 App**（例如知乎動態摘要）上下行文字還是會黏在一起。noto3 改為：

| 項目 | noto2 | noto3（現行） |
|------|-------|----------------|
| 做法 | 拉高行高 | 縮放字形以符合 Noto 大小，行高抄 Noto |
| CJK 字形 | 原尺寸 | 縮放 **0.905**、上移 **24**；advance 不變 |
| 拉丁等非全形 | 原尺寸 | 縮放 **0.95**、上移 **10**；advance ×0.95 |
| 垂直度量 | hhea／typo／win 皆 1044/-282 | Sans：hhea `1160/-288`、typo `880/-120`、win `1160/288`；Serif：hhea `1151/-286`、win `1151/286` |
| fsSelection | `0x00c0`（含 USE_TYPO_METRICS） | `0x0040`（僅 REGULAR，與 Noto 相同） |
| BASE | 自建／沿用底本 | 直接採用 Noto 的 BASE |
| 複合字形 | 可能保留 | 分解（decompose）後再縮放 |
| 模組版本 | `1.0.1-noto2`／versionCode **10102** | `1.0.1-noto3`／versionCode **10103** |

字碼對應、GSUB 規則、三個版本與字型內部名稱都與 noto2 相同。舊版腳本保留於 [`scripts/noto2/`](scripts/noto2/)，可重現 noto2 建置。

## 三個版本

常字目標分 **plain、-S、-W** 三個版本，字型內部名稱（TTC 與 Windows TTF）各自獨立，不會互相覆蓋或混用快取：

| 版本 | 底本 | 簡體碼位處理 | 英文家族名 | 中文家族名 | PostScript 名（TC 面） | Magisk 模組 ID |
|------|------|-------------|-----------|-----------|----------------------|---------------|
| **plain** | IansuiMOE-Regular.ttf | 保留簡體字形；無詞組轉換 | Changzi Plain CJK | 常字 plain CJK | ChangziPlainCJKTC-Regular | `changzi_noto_cjk_plain` |
| **-S** | Changzi-Regular-S.ttf | 簡體碼位連到繁體字形（一簡多繁 80 字保留簡體）；有「台風→颱風」詞組規則 | Changzi-S CJK | 常字-S CJK | ChangziSCJKTC-Regular | `changzi_noto_cjk` |
| **-W** | Changzi-Regular-W.ttf | 字碼覆蓋與 -S 相同；排版驗證中簡轉繁行為與 -S 一致 | Changzi-W CJK | 常字-W CJK | ChangziWCJKTC-Regular | `changzi_noto_cjk_w` |

TTC 內五個面的名稱為「家族名＋面別」：JP 日／KR 韓／SC 簡／TC 繁／HK 港，例如「常字-W CJK 繁」；Windows TTF 只有 TC 面（家族名「… CJK TC」／「… CJK 繁」）。

三個版本的模組 **互斥**，安裝時會檢測其他版本是否已安裝。同版本可從 noto2 直接覆蓋更新為 noto3。

## 輸出檔案

建置後產生（以 -S 為例；plain／-W 同理）：

- `NotoSansCJK-Regular.ttc` / `NotoSerifCJK-Regular.ttc`（5 面；度量分別比照 Noto Sans／Serif）
- `windows/Changzi-{Plain|S|W}-CJK-TC-Win.ttf`（單檔 TTF，Windows 用；度量採 Sans；三版本家族名不同以避免 GDI 快取衝突）
- `windows/Changzi-{Plain|S|W}-CJK-TC-Win.woff2`（網頁／UserScript 用；與同版 Windows TTF 內容相同，僅壓縮格式不同；由 `make_windows_ttf.py` 以 fontTools + brotli 產生）
  - `Changzi-Plain-CJK-TC-Win.woff2`（家族名 `Changzi Plain CJK TC`）
  - `Changzi-S-CJK-TC-Win.woff2`（家族名 `Changzi-S CJK TC`）
  - `Changzi-W-CJK-TC-Win.woff2`（家族名 `Changzi-W CJK TC`）
- Magisk / KernelSU 模組（`scripts/mkmod.py`）：
  - `Changzi-CJK-NotoReplace-module-plain-v1.0.1-noto3.zip`（`changzi_noto_cjk_plain`）
  - `Changzi-CJK-NotoReplace-module-v1.0.1-noto3.zip`（`changzi_noto_cjk`）
  - `Changzi-CJK-NotoReplace-module-W-v1.0.1-noto3.zip`（`changzi_noto_cjk_w`）

v2.0.0 Release 只提供 5 個檔案：`Changzi-{Plain,S,W}-CJK-TC-Win-v2.0.0.ttf`、`Changzi-S-CJK-TC-Win-v2.0.0.woff2`、`Changzi-CJK-NotoReplace-module-v2.0.0.zip`（-S 模組）。腳本仍可產生 TTC、-W／plain 模組與其他 woff2（見建置步驟 5），但未發佈。

各 Release（v2.0.0、v1.0.1-noto3-moe、v1.0.1-noto3）的完整資產校驗和見 [`SHA256SUMS.txt`](SHA256SUMS.txt)。發佈說明見 [`RELEASE_NOTES_v2.0.0.md`](RELEASE_NOTES_v2.0.0.md)、[`RELEASE_NOTES_noto3.md`](RELEASE_NOTES_noto3.md)。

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

### 源字型與 Noto 參考檔

建置腳本需要源字型（放在 `--src-dir`，預設 `src/`）以及 Noto 參考 TTC（`--ref-dir`，預設 `ref/`，需含 `NotoSansCJK.ttc` 以複製 BASE 表）。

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
| `NotoSansCJK.ttc`（放 `ref/`） | BASE 表來源；度量對照 | OFL 1.1 | 同上（Android 同款 TTC） |

**授權注意**：霞鶩文楷系列有保留字型名稱「霞鶩／LXGW」，本專案輸出字型不使用這些名稱，符合 OFL 要求。

### 預先計算的資料檔

以下檔案放在 `--work-dir`（預設 `work/`）；`klee_jp_cps.json`／`target_cps.json` 若 work 目錄沒有，會改讀 `scripts/` 內附檔：

- `target_cps.json`：Noto CJK 的所有碼位集合（由 `analyze_sources.py` 生成）
- `fill_plan.json`：補字方案（由 `plan_fill.py` 生成）
- `klee_jp_cps.json`：JP 面要用 Klee One 覆蓋的碼位清單（由 `klee_diff.py` 生成）

```bash
python scripts/analyze_sources.py
python scripts/plan_fill.py
python scripts/klee_diff.py
```

## 建置步驟（noto3）

### 1. 準備源字型與參考檔

下載上述字型，放入 `src/`（或 `--src-dir`）；將 `NotoSansCJK.ttc` 放入 `ref/`（或 `--ref-dir`）。

### 2. 執行建置腳本

以環境變數 `CZ_BASE` 選擇版本底本（亦可只改檔名對應）：

```bash
# -S
CZ_BASE=Changzi-Regular-S python scripts/build_changzi_noto.py \
  --out-dir work/out_3/S --src-dir src --work-dir work --ref-dir ref

# -W
CZ_BASE=Changzi-Regular-W python scripts/build_changzi_noto.py \
  --out-dir work/out_3/W --src-dir src --work-dir work --ref-dir ref

# plain
CZ_BASE=IansuiMOE-Regular python scripts/build_changzi_noto.py \
  --out-dir work/out_3/plain --src-dir src --work-dir work --ref-dir ref
```

參數說明：
- `--out-dir`：輸出目錄（亦可位置參數）
- `--src-dir`：源字型目錄（預設 `src/`）
- `--work-dir`：工作目錄（`fill_plan.json` 等；預設 `work/`）
- `--ref-dir`：Noto 參考目錄（需含 `NotoSansCJK.ttc`；預設 `ref/`）
- 縮放係數可選覆寫：`S_CJK`／`DY_CJK`／`S_LAT`／`DY_LAT` 環境變數（預設 0.905／24／0.95／10）

建置會自動呼叫同目錄的 `make_windows_ttf.py` 產生 Windows TTF。

### 3. 打包 Magisk 模組與 Release 資產

需先備好模組樣板目錄（含 `META-INF/`、`licenses/`、`customize.sh`）：

```bash
python scripts/mkmod.py \
  --build-root work/out_3 \
  --module-template work/module_1a \
  --release-dir release-noto3
```

### 4. 驗證與預覽（可選）

```bash
CZ_BASE=Changzi-Regular-S python scripts/verify.py work/out_3/S \
  --noto2-out work/out_1c/S --ref-ttc ref/NotoSansCJK.ttc

python scripts/measure.py work/out_3/S/NotoSansCJK-Regular.ttc 3

python scripts/preview.py \
  --noto-ttc ref/NotoSansCJK.ttc \
  --noto2-ttc <noto2 的 -S TTC> \
  --noto3-ttc release-noto3/S/NotoSansCJK-Regular-S.ttc \
  --out-dir release-noto3/preview
```

### 5. v2.0.0：筆畫加粗、版本號、模組（需要 `skia-pathops`、`uharfbuzz`、`ots-python`）

以 noto3-moe 的 Release 資產為輸入（`moe_release/` 放 `Changzi-{Plain,S,W}-CJK-TC-Win-noto3-moe.ttf`、`Noto{Sans,Serif}CJK-Regular-{plain,S,W}.ttc` 與三個 noto3-moe 模組 zip）：

```bash
pip install skia-pathops uharfbuzz ots-python

# 1) 加粗（CJK +3／西文 +1.5，逐字回退；有快取，可分版本跑）
python scripts/embolden.py --src-dir moe_release --out-dir work/b3 --variants S,W,plain

# 2) 寫入 Version 2.000、改成 v2.0.0 檔名、轉 woff2（其他表逐位元組保留）
python scripts/set_version.py --in-dir work/b3 --out-dir release-v2.0.0 --version 2.0.0

# 3) 打包模組（以 noto3-moe 模組為樣板；versionCode 20000）
python scripts/mkmod_v2.py --template-dir moe_release --template-tag v1.0.1-noto3-moe \
  --font-dir release-v2.0.0 --out-dir release-v2.0.0 --version 2.0.0 --version-code 20000

# 4) 驗證（每個檔案一個行程）
python scripts/verify_v2.py release-v2.0.0/NotoSansCJK-Regular-S.ttc S --ref-dir moe_release \
  --win-ttf release-v2.0.0/Changzi-S-CJK-TC-Win-v2.0.0.ttf --ots

# 5) 粗細對比圖
python scripts/preview_weight.py --out release-v2.0.0/compare_weight_v2.0.0.png \
  --font "noto3-moe=moe_release/Changzi-S-CJK-TC-Win-noto3-moe.ttf" \
  --font "v2.0.0=release-v2.0.0/Changzi-S-CJK-TC-Win-v2.0.0.ttf"
```

### 重現 noto2（舊版）

見 [`scripts/noto2/README.md`](scripts/noto2/README.md)。

## 安裝

### 網頁／UserScript

`.woff2` 與同版 Windows TTF 內容相同（只是壓縮格式），可用 `@font-face` 的 `url()` 載入，或作為本機未安裝字型時的備援；已通過 OTS 檢查。Release 資產見 [`v2.0.0`](https://github.com/JackalZheng/Changzi/releases/tag/v2.0.0)：

- [Changzi-S-CJK-TC-Win-v2.0.0.woff2](https://github.com/JackalZheng/Changzi/releases/download/v2.0.0/Changzi-S-CJK-TC-Win-v2.0.0.woff2)

例如：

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
2. 選擇對應版本的 `Changzi-CJK-NotoReplace-module-v2.0.0.zip`（v2.0.0 只發佈 -S 模組；-W／plain 請用 `*-v1.0.1-noto3-moe.zip`）
3. 重新開機
4. 檢查：設定、瀏覽器、閱讀 App；測試韓文／日文頁面；粗體中文

**還原**：
- 正常：KernelSU → 模組 → 移除 → 重新開機
- 開機失敗：進入安全模式（模組全停用）後移除
- 或 adb shell：`su -c 'touch /data/adb/modules/changzi_noto_cjk/remove'` 再重開（依實際模組 ID 替換）
- 最後手段：recovery 刪除 `/data/adb/modules/changzi_noto_cjk*`

**注意**：
- 三個版本的模組 ID 互斥；換版前請先移除其他版本並重開機；**同版本可直接覆蓋安裝（noto2 → noto3 → noto3-moe → v2.0.0）**
- 只替換 `.ttc` 檔，**不修改** `fonts.xml`
- 手動安裝 `.ttc` 時，請把 `-S`／`-W`／`-plain` 後綴去掉，改回原名 `NotoSansCJK-Regular.ttc`／`NotoSerifCJK-Regular.ttc`

### Windows

1. noMeiryoUI 先套回原字型，登出再登入
2. 設定 → 個人化 → 字型，解除安裝舊版常字字型
3. **清除字型快取**（系統管理員 PowerShell）後**重新開機**
4. 安裝對應版本：`Changzi-{Plain,S,W}-CJK-TC-Win-v2.0.0.ttf`（noto3 為不帶版本號的 `Changzi-{Plain,S,W}-CJK-TC-Win.ttf`；右鍵 → 為所有使用者安裝）
5. **再次重新開機**
6. noMeiryoUI 選對應家族名（例如「常字-S CJK 繁」）→ 套用 → 登出再登入

## 樣張

請見 `samples/` 目錄（多為早期建置對照；行高／墨跡以 noto3 Release 預覽圖為準）。

## 授權

SIL Open Font License 1.1，全文見 [`licenses/`](licenses/) 目錄。本專案包含以下上游字型：

- **常字 Changzi**（OFL 1.1，衍生自芫荽 Iansui）
- **芫荽 Iansui**（OFL 1.1）
- **Klee One**（Fontworks，OFL 1.1）
- **霞鶩文楷 LXGW WenKai**（OFL 1.1，保留名稱「霞鶩／LXGW」）
- **霞鶩文楷 TC／KR**（OFL 1.1，保留名稱）
- **全字庫正楷體 TW-Kai**（國家發展委員會，OGDL-TW 1.0 / OFL 1.1）
- **Noto Sans CJK**（Adobe / Google，OFL 1.1）

## 限制與已知問題

1. **只有一種字重**；手機主題字型會優先。
2. **韓文與日文字形**：來自其他字型（霞鶩文楷 KR、Klee One），並非常字原生字形。
3. **plain 版本來源**：`IansuiMOE-Regular.ttf` 未公開發布，僅用於生成 plain 版本的預建置檔（Release assets）。
4. **Windows 字型快取**：雖已改用各自唯一家族名，仍建議清除快取以防混用舊版。
5. **檔案大小**：每個輸出 `.ttc` 約數十 MB，Windows `.ttf` 約同量級，對應 `.woff2` 約 12–13 MB，Magisk 模組 `.zip` 約含兩個系統檔名的 TTC。
6. **CI／自動建置**：因檔案大小與需下載多個上游字型，本專案**不在 CI 中建置字型**。建置請在本機執行；產出 `.ttc`／`.ttf`／`.woff2`／`.zip` 發布為 Release assets，**不 commit 到 git**。Python 腳本的語法檢查已納入 CI。

## 技術細節

### 字形補充邏輯（`plan_fill.py`）

1. **韓文優先**：韓文區塊 → `LXGWWenKaiKR-Regular`
2. **Ext-B**：U+20000–U+2A6DF → `TW-Kai-Ext-B-98_1`
3. **相容漢字別名**：嘗試 NFD 正規化後建立 alias
4. **最後備援**：`NotoSansCJKtc-Regular`

### JP 面特別處理

- 從 `klee_jp_cps.json` 讀取要用 Klee One SemiBold 覆蓋的日文碼位
- 導入 Klee 的 GSUB／GPOS 規則並遞迴導入替代字形
- Klee 字形縮放 1.10 倍（補字階段；之後再套用 noto3 全域縮放）

### 度量與行高（noto3）

- **Sans 檔**：hhea `1160 / -288 / 0`、sTypo `880 / -120 / 0`、usWin `1160 / 288`
- **Serif 檔**：hhea `1151 / -286 / 0`、sTypo `880 / -120 / 0`、usWin `1151 / 286`
- **Windows TTF／woff2**：採用 Sans 數值；vhea `500 / -500 / 0`；垂直原點 880（與 Noto VORG 相同）
- **fsSelection**：`0x0040`（REGULAR）；**不開** `USE_TYPO_METRICS`
- **Magisk 模組**：version `1.0.1-noto3`，`versionCode=10103`，author **JackalZH**

## 相關專案

- 主專案：[Changzi 常字](https://github.com/JackalZheng/Changzi)
- 上游：[芫荽 Iansui](https://github.com/ButTaiwan/iansui)、[Klee One](https://github.com/fontworks-fonts/Klee)、[霞鶩文楷](https://github.com/lxgw/LxgwWenKai)
- Release：[v2.0.0](https://github.com/JackalZheng/Changzi/releases/tag/v2.0.0)（現行）、[v1.0.1-noto3-moe](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto3-moe)、[v1.0.1-noto3](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto3)

## 致謝

- [芫荽 Iansui](https://github.com/ButTaiwan/iansui)（But Ko 與 The Iansui Project Authors）
- [Klee One](https://github.com/fontworks-fonts/Klee)（Fontworks / The Klee Project Authors）
- [霞鶩文楷](https://github.com/lxgw/LxgwWenKai)（LXGW / The LXGW WenKai Project Authors）
- [全字庫正楷體](https://data.gov.tw/dataset/5961)（國家發展委員會）
- [Noto Sans CJK](https://github.com/notofonts/noto-cjk)（Adobe / Google）

---

**專案維護者**：JackalZH  
**最後更新**：2026-12-17
