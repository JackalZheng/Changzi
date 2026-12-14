# noto2 建置腳本（舊版，可重現）

此目錄保留 **v1.0.1-noto2**（Option 1A 行高 `1044/-282`，`USE_TYPO_METRICS` 開啟）實際使用的建置／驗證腳本，方便日後重現舊版資產。

**現行產物請用上一層的 noto3 腳本**（`scripts/build_changzi_noto.py` 等）。Release 見 [v1.0.1-noto3](https://github.com/JackalZheng/Changzi/releases/tag/v1.0.1-noto3)。

## 建置

```bash
# 在 noto-replace/ 目錄下；共用資料（fill_plan、klee_jp_cps）與源字型路徑同主 README
python scripts/noto2/build_changzi_noto.py \
  --variant S \
  --src-dir fonts \
  --work-dir work \
  --out-dir output-noto2 \
  --magisk-module
```

`make_windows_ttf.py`（同時產出 `.ttf` 與 `.woff2`）與 `verify.py` 由建置腳本／手動呼叫，路徑皆相對於本目錄。

## 與 noto3 的差異（摘要）

| 項目 | noto2 | noto3 |
|------|-------|-------|
| 做法 | 拉高行高（Option 1A） | 縮放字形以符合 Noto 大小，行高抄 Noto |
| 垂直度量 | hhea／typo／win 皆 1044/-282 | Sans 比照 Noto Sans；Serif 比照 Noto Serif |
| fsSelection | `0x00c0`（含 USE_TYPO_METRICS） | `0x0040`（僅 REGULAR，與 Noto 相同） |
| 模組版本 | `1.0.1-noto2`／versionCode 10102 | `1.0.1-noto3`／versionCode 10103 |
