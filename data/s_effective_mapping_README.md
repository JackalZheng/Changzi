# -S 有效單字流程推導表

這是現存原表＋STMulti＋Var_tw 的程式推導，不是已交付／手機字型實測；未更動任何原始表或字型。

## 檔案與欄位
- s_effective_mapping.tsv：全部 Chars_st 與 Var_tw 來源聯集（含自映射、被排除與未產生有效映射者）。
- s_effective_mapping.json：相同資料，另附 metadata、identity_candidates、proposed_differences、tai_gsub_exceptions；陣列保留候選分隔。
- s_identity_candidates.tsv：全部 identity 來源及候選。
- s_proposed_effective_diff.tsv：原表／提案候選或有效結果不同者，effective_changed 判斷是否真正影響該程式流程。
- s_tai_gsub_exceptions.tsv：-S 另外嘗試加入的台→颱／檯詞組。

閱讀應使用 effective_target 作「單字主要顯示目標的推導值」，並搭配 action 與 all_candidates。action=relink 才表示程式要求重連；identity 僅表示不要求重連，不能推論手機仍是原簡體輪廓。不得拿 composed_target 或 raw_primary 直接當有效目標。

source：原字碼；effective_target：經排除規則後目標；other_candidates：原表候選中不等於 effective_target 者（不是少見字判斷）；all_candidates：原表全部候選，Var_tw-only 無原表候選時為空；raw_primary：原表首選；composed_target：排除前合成目標；excluded_by：STMulti 來源與行號；mapping_origin：合成來源；chars_st_line／var_tw_line：各原檔行號。verification 一律標示 program_inferred_not_font_tested。

## 合成順序與證據
converto.py:408–415 解析只取第一目標、略過同字；:455–464 先建 Chars_st，再逐項合成 Var_tw（來源不在當時 values 才寫入），最後目標做一次 Var_tw 替換，非遞迴。:428–442 在 -S mulset=1 讀 STMulti1 和 STMulti2；:373–378 跳過後才 cmap 重連且檢查目標存在。convertf.py:233–239、261–268、297–348 為對應 FontForge 路徑。fix_moe_metrics.py:66–91、137–169 再依相同單字表且排除 STMulti 重連；這不是復原既有輸入映射。

-S 仍有台→颱／檯 GSUB 例外（converto.py:480–492），詞組輸出不能只看單字表。列出的詞組仍需字型有全部碼位才會加入（:523–541），故是嘗試條目，非字型實測。

dec.py:29–42 只產生 proposed/review；未見採用提案證據。差異表是「若採用 proposed 並維持現有 STMulti／Var_tw」的反事實推導，不代表已採用；不使用 review 自動理由作常用度證據。

## 計數
{
  "total": 4033,
  "chars_st_sources": 3995,
  "var_tw_sources": 39,
  "identity": 197,
  "relink": 3836,
  "proposed_diff_rows": 26,
  "proposed_effective_changed": 15,
  "gsub_phrase_entries": 85
}

## 31字抽樣
- 发→发（identity）；候選 发/發/髮
- 后→后（identity）；候選 后/後
- 干→干（identity）；候選 干/幹/乾/榦
- 里→里（identity）；候選 里/裡
- 几→几（identity）；候選 几/幾
- 余→余（identity）；候選 余/餘
- 准→准（identity）；候選 准/準
- 云→云（identity）；候選 云/雲
- 松→松（identity）；候選 松/鬆
- 系→系（identity）；候選 系/係/繫
- 冲→冲（identity）；候選 衝/沖
- 钟→钟（identity）；候選 鍾/鐘/鈡
- 复→复（identity）；候選 復/複/覆/复
- 历→历（identity）；候選 歷/曆
- 尽→盡（relink）；候選 盡/儘
- 签→签（identity）；候選 簽/籤
- 苏→蘇（relink）；候選 蘇/甦/囌
- 胡→胡（identity）；候選 胡/鬍/衚
- 须→須（relink）；候選 須/鬚
- 面→面（identity）；候選 面/麵
- 斗→斗（identity）；候選 斗/鬥/鬭
- 范→范（identity）；候選 范/範
- 采→采（identity）；候選 采/採/寀
- 丑→丑（identity）；候選 丑/醜
- 游→游（identity）；候選 游/遊
- 划→划（identity）；候選 划/劃
- 征→征（identity）；候選 征/徵
- 托→托（identity）；候選 托/託
- 郁→郁（identity）；候選 郁/鬱
- 致→致（identity）；候選 致/緻
- 周→周（identity）；候選 周/週/賙
