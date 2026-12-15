# 葉澄汐 · 20261215-yeh-lining

[原裝](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/candidate/) · [混搭](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/mixed/models/) · [進度及三視角影片](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/status.html) · [三視角合輯](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/全動作三視角.mp4) · [原速盲看](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/blind.html) · [前輪紀錄](stance-candidate.md)

這一輪處理開包左肩的 LOD1 暗點。沿用 stance 的完整模型、BLEND、動作與表面，未併入野炊肩部試算。採用版仍是 20261213-yeh-drape。

## 開包第 29 號取樣

[完整](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/ray-full-back.jpg) · [原 LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/ray-lod-back.jpg) · [新 LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shirt-lod-back.jpg) · [替換上衣並卸下水壺](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shirt-lod-alternate.jpg)

從開包同一鏡位取六條射線。[原始交點](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/ray.json)顯示白衣內襯在原 LOD1 比表布靠近鏡頭約 0.91–2.21 mm。保留袖片，恢復白衣表布、內襯兩層各自的完整三角形索引。原裝與替換款共四處改動。[修補收據](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/topology/shirt/receipt.json)保存輸入、輸出與二進位區塊指紋。原裝繪製三角形從 455,804 增至 458,054，完整模型為 724,138。

[修後取樣](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shirt.json)顯示兩款均改為表布在前，六處距離與完整模型一致。在 825 × 670 截圖中，左上角為原點，取 x 337–376、y 343–413。相對完整模型，單色通道最大絕對差超過 30 的像素由 64 降到 0，區內峰值 157 → 0。全畫面同門檻由 292 降至 198。[統計與取樣位置](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/topology/pixels.json)。不能由一個鏡位推定整段沒有穿插。

## 本機檢視

[葉澄汐專頁](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/viewer.html)使用本機 8687 專案服務。共用候選清單曾超時，本頁從 [四份模型的清單與來源雜湊](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/viewer-sources.json)載入原裝、混搭的完整與 LOD1。檢視器依現有展示頁和程式生成，若更新檢視器或模型，需重新執行 [build_viewer.py](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/build_viewer.py)。此頁不更新 Drive 索引。

[直接載入記錄](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/entry.json)含原裝完整、原裝 LOD1 與混搭 LOD1。各載入 163 段，開包 61 幀，曝光 0.85。[專頁切換](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/quick-entry.json)與直接載入的結果相符，另驗[混搭完整模型](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/fourth-entry.json)。混搭卸下水壺後可見網格由 177 降至 173，完整模型繪製 720,306 面，LOD1 繪製 455,836 面。

## 同版驗證

[原裝指紋](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/candidate-index.json) · [混搭指紋](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/mixed/index.json) · [結構和時序](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/check.json) · [試匯收據](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/mixed/receipt.json)

- 原裝和混搭各 331 檔。完整 GLB、BLEND 各有獨立副本。**原裝與混搭共用 328 個表面附檔的硬連結，請勿原地覆寫。** 後續要更動表面時請在新目錄寫新檔。原裝逐檔核對 SHA-256，混搭核對檔案身分和索引。混搭重新試匯兩份 GLB，複核來源、profile、顎寬、完整 GLB 和穿搭設定相同後複製已驗證的混搭 BLEND。
- 結構 0 錯誤、4 項警告。使用相同完整 GLB 的 [stance FBX 回讀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/freshness.json)已通過。對 lining 路徑交叉檢查，舊收據的[來源路徑不符](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/previous-package-path-check.json)。已另由 lining 路徑重匯[新版 Generic 套件](../../../Art/_incoming/yeh-l15-unity/)，[逐件檢查](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/package-check.json)核對 164 份 FBX、163 份形態附檔和 130 個事件。[版本稽核](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/freshness.json)通過，回讀 121 骨與全部時序。FBX 不含逐幀衣物表面，遊戲端仍須接入事件、形態和物理。
- [野炊試修的新版 LOD1 回歸](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/lining.json)以 60 幀比較。先前 LOD1 衣身對右袖根由 4,716 增至 4,790 對。新 LOD1 為 5,476 → 5,447 對，與完整模型一致。袖根和皮膚仍有局部增加，抽看 7、23、24、44 號取樣仍見左肩小點。[1 mm 格距試算](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/scale.json)中增加 5% 位移無改善，增加 10% 或 15% 有一個面幀出現法線異常，未套用。
- [全片核對](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/reel-audit.json)已完整解碼 5,950 幀，核對 163 段 SHA-256、章節 ID、起訖時間，總長 198.333 秒。完整 GLB 與各段表面在兩版均一致。影片只代表完整原裝，未驗全段混搭和 LOD1。轉錄曾在第 119、153 段後停止，恢復時以完整模型和已完成片段的雜湊確認來源。
- [原速盲看測試](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/blind-test.json)用測試模式確認先播放後揭名，未寫入真人審閱紀錄。原速盲看依完整模型 SHA-256 固定亂序，三鏡位無標籤。先記錄方向、意圖與主動側，再揭示骨架幀、合輯時間和事件。可匯出審閱紀錄。播放紀錄不計為人工裁定，仍須補參照、五欄美術、過渡、互動道具、即時解算和 Unity 實測。

## 本機清理

在同版交付與回讀成功後，依[清單](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/maintenance/plan.json)清理 fit、stance 的中間模型、舊匯出物、重複試算和快取。[清理收據](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/maintenance/result.json)記錄移除 3,040 檔及 3 個舊試版目錄連結。C 槽可用空間從 9,197,305,856 增至 76,323,467,264 bytes，增加約 67.13 GB。保留採用版、integrated 輸入基準、最新原裝和混搭、重建來源、影片與審閱紀錄。未改 Drive。

[清後驗證](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/maintenance/postcheck.log)與 [FBX 複驗](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/maintenance/fbx-recheck.json)分列。舊版已移出候選清單，重建輸入由最新原裝加 9 個差異檔組成。[還原腳本](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/maintenance/restore.py)不帶參數時檢查重建對應，帶 fit 或 stance 時在原本的 candidate 目錄建立獨立副本並逐檔驗 SHA-256，單版需約 10.2 GB。歷史試算若使用舊版路徑需先還原，快取由對應試算腳本產生。先前的舊混搭及 FBX 收據僅供追溯。

## 野炊肩部與表演複驗

[本機切換預覽](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/cook.html) · [原版和試修斜背影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/inset.mp4) · [逐幀比較](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/comparison.json) · [四版切換收據](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/cook-check.json)

野炊 chr_cook_camp 的試修只作用在預覽記憶體，保留首尾幀。先使用前輪外衣修正，再將局部內襯向內移最多 2.4 mm，寬度參數 16 mm。原裝與混搭的完整和 LOD1 模型都通過試修、原版、再試修的 60 幀 SHA-256 比對。原版指 lining 候選。頁面需由專案根目錄的本機服務開啟。

- 完整原裝第 7、23、24、44 幀共 31 條射線，最近交點由[內襯](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/depth.json)改為[表布](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/inset-depth.json)。左鏡位 x 156–188、y 292–344，RGB 均值低於 160 的像素累計由前輪試修 4,320 降到 3,900，第 5–55 幀由 421 降到 0。首尾區仍有暗色，取樣包含陰影及 JPEG 誤差。
- [完整模型](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/inset-full.json)白衣與背心相交的三角形對累計由原版 47,461 降至 23,121，[LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/inset-lod.json)由 41,243 降至 20,410。但與前輪外衣試修相比，兩版各增加 82、95 對，白衣與身體也增加 21、20 對。其他受測組合總數不變。這些計數無法量出穿透深度，也未涵蓋布料自交。保留為試修，未寫入候選、FBX 或採用版。
- 重建時從 stance 的 qa 目錄執行 `python -B shoulder/inset.py` 及 `node shoulder/inset.mjs`，再執行 `python -B shoulder/compare_inset.py`。瀏覽器取樣需同一個 65083 偵錯工作階段及 8687 本機服務。[清理收據](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/inset-cleanup.json)記錄本輪移除的 57 檔。保留差量、四張證據圖和影片，移除其餘 56 張試算圖及解碼暫存。
- [表情與視線報告](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/performance/README.md)及[逐段清單](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/performance/clips.csv)對照採用版。四份 GLB 各 9,291 條既有曲線的插值、時間和權重相同。162 段有表情、視線及口型變化，單幀 Idle_Art 例外。122 段有眨眼，另 41 段與採用版同樣全零。新增單眼眨眼和顎寬無片段主動驅動。仍需原速審閱、遊戲目標和道具接觸、即時物理與 Unity 實測。

## 野炊表布試修

[新版表布對照](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/cook-shell.html) · [原版與試修影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/shell.mp4) · [四模型切換](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/shell-check.json) · [逐幀差異](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/shell-comparison.json)

沿用 safe 外衣修正，取消前輪內襯內移。只在白衣表布表面點 257035 附近以 16 mm 寬度參數向外補最多 3 mm。新增位移在第 0–3 和 57–59 幀為零，第 6–54 幀全量，首尾幀與 lining 資料逐位元相同。加寬為 22 mm 曾增加左袖相交，舊漸入漸出也讓第 2、3、57、58 幀局部惡化，詳見[寬度試算](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/width22.json)和[時序試算](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/ramp6.json)。只在預覽套用，保留舊內襯對照頁以查差異。

- [取樣射線](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/shell-depth.json)的 31 處均先命中表布。相較 safe，第 5–55 幀同區暗像素合計 421 → 0，全段 4,320 → 3,885。相較 safe，[完整](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/shell-full.json)與 [LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/shell-lod.json)各受測組合逐幀相交數均未增加，白衣與背心累計分別減少 19 和 14 對。此結果僅比較數量，不能推定每一對相交的位置相同。
- 相較未套用 safe 的 lining，白衣與背心由 47,461 → 23,020 和 41,243 → 20,301。右袖與身體單幀最多仍增加 98 和 104 對，白衣與左、右袖最多增加 58 和 16 對。未達整段無回退，未合入正式交付。
- [完整原裝兩個斜背視角](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/shell-gaps.json)以 1 mm 格距跟隨肩部，軀幹皮膚或背心出現在最前方的取樣數合計 149,774 → 11,270。第 6–53 幀 121,205 → 18，仍見第 6、7、11、19–26 幀。格點可穿過衣物開口打到另一側，最大視線間距 185.50 mm 出現在第 54 幀（1.8 秒），不可當作局部穿透深度。
- [清理紀錄](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/shell-cleanup.json)再移除 57 檔。重建時在 stance 的 qa 執行 `python -B shoulder/shell.py`、`node shoulder/shell.mjs` 和 `python -B shoulder/shell_gaps.py`。Blender 以背景模式執行 `shoulder/clearance/shell.py`。在 lining 的 qa 執行 `python -B cook_shell.py` 和 `node test-shell.mjs` 後，在 stance 的 qa 執行 `python -B shoulder/compare_shell.py` 和 `python -B shoulder/audit_shell.py`。

## 野炊袖縫試修

[袖縫試修與原候選切換](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/cook-bound.html) · [兩個斜背鏡位的修前修後影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound.mp4) · [四版切換紀錄](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/bound-check.json) · [第 23 幀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-023.jpg) · [第 44 幀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-044.jpg)

沿用 lining 的第 39 段 chr_cook_camp。固定左袖附近 169 個白衣頂點，20 mm 內逐步減少位移。右側僅調整捲袖外層 43 點，固定會新增衣袖交點的頂點，保留第 0–2 及 57–59 幀的右袖原位。先前右袖第 1、2、57、58 幀的相交增加已消除。原裝、混搭各兩種精度均測過試修、原版、再試修的 60 幀資料指紋。試修只套用在此頁，未併入 GLB、BLEND 或 FBX。

[完整模型](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/bound-full.json)與 [LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/bound-lod.json)各 45 組、60 幀的相交三角形對數均未高於原候選同一幀。下表為全段加總。左、右袖與白衣沒有新增相交面對，身體、背心則仍有相交位置變動。

| 配對 | 完整原裝 | 原裝 LOD1 |
|---|---:|---:|
| 白衣與身體 | 35,257 → 20,967 | 33,801 → 20,144 |
| 白衣與背心 | 47,461 → 26,833 | 41,243 → 24,118 |
| 白衣與左袖 | 25,392 → 25,298 | 25,392 → 25,298 |
| 白衣與右袖 | 5,476 → 5,473 | 5,476 → 5,473 |
| 右袖與身體 | 27,416 → 24,685 | 25,744 → 23,096 |

[完整原裝 1 mm 取樣](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-gaps.json)兩鏡位外露合計 149,774 → 12,202，第 6–53 幀 121,205 → 232。前輪表布試修為 11,270 和 18，外露較少但袖縫有回退。[原先 31 處](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-depth.json)都先命中表布，另有左肩黑點和右肩膚色殘留。[暗像素與相交統計](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-comparison.json)以 lining 為基準。[三角形檢查](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-shape.json)未發現法線翻轉，白衣原長至少 3 mm 的邊最長拉到 2.08 倍，右袖第 57 幀修正量的單幀變化最大為 5.58 mm。未驗布面自交，尚需處理拉伸、露點及原速連續性。

[清理收據](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/bound-cleanup.json)記錄移除 258 個中間檔。從 stance 的 qa 執行 `python -B shoulder/bound.py` 由保留的左肩差量和右袖資料重建，`node shoulder/bound.mjs` 重建畫面，`python -B shoulder/bound_gaps.py` 重算兩鏡位，`python -B shoulder/bound_shape.py` 獨立比對形狀。以 Blender 背景執行 `shoulder/clearance/bound.py`。在 lining 的 qa 執行 `python -B cook_bound.py` 及 `node test-bound.mjs`，回到 stance 的 qa 執行 `python -B shoulder/compare_bound.py` 和 `python -B shoulder/audit_bound.py`。重建更早的袖縫遮罩前需在 shoulder 執行 `python -B -c "from source import *; x.tofile(out/'seam-input.frames')"`。

## 循環與接回

[固定鏡位原速對照](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/index.html) · [跑停影片](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/fixed-run-stop.mp4) · [跑跳影片](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/fixed-run-jump.mp4) · [逐段核對表](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/review.csv) · [驗證收據](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/receipt.json)

依[動作規格](../../../Data/character-anims/character-anims.json)三套資料的 action_id 直接配對，151 段有對應，34 段指定循環、117 段單次，12 段未直接配對。未由檔名推論遊戲播放規則。完整 lining 原裝 GLB 有 329,413 個被三角形引用的表面點，包含各裁片，不等同鏡頭可見點。163 段 5,950 幀解碼並核對 SHA-256，再量首尾世界座標差。循環中僅待機有點位差超過 10 mm，其次為步行瀏海 2.55 mm。原 GLB 的 27 個循環從第一鍵至最後一鍵的時距比規格 frames 少一格，另 7 個相同。採用版時序保留。蹲滾仍為 92 個樣本、91 格時距，與規格 20 格不同。

### 切換位置

[19 組接回](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/anchor-cuts.csv)將世界表面差、Root 位移及扣掉 Root 平移的骨架差分列。翻滾首尾 Root 移動 3,514.95 mm，扣除平移後的髖、頭、雙手、雙足首尾均小於 0.001 mm。切入 Roll to standing idle 時若不延續世界位置會回跳，兩段也都有第 16 幀 ev_end_lock，遊戲內不可假設直接串播兩段即可。Run to jump 片尾接 chr_jump 開頭仍有 97.30 mm 六點 RMS，未認定能直接相接。

[跑步相位](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/phase.csv)從 F0 起算。比較片上排跑到 F22，下排調整一輪跑步的起點，兩排均在影片 F22 開始同一過渡段。下排跑停接點 F6 的六點姿勢 RMS 由 295.094 降至 0.580 mm，跑跳 F4 由 250.237 降至小於 0.001 mm。前後單幀位移向量差仍有 44.586 和 40.559 mm，姿勢相近不能保證速度銜接。[影片核對](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/fixed-comparison.json)保留每格來源和腳步事件對應，[瀏覽器測試](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/browser.json)確認兩片 1× 播放和前後逐幀。跑步原 F5、F16 腳步在上排出現在影片 F4、F15，跑停下排 F9、F20，跑跳下排 F0、F11。未變更遊戲控制、事件或輸入延遲。

### 待機水壺

[試修切換](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/idle.html) · [首尾量測](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/idle.json) · [接觸檢查](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/idle-bvh.json) · [四版驗證](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/../idle-check.json)

只修改檢視器記憶體中的 chr_idle F0–5，讓 F0 對齊 F60。水壺與壺口一起做剛體擬合，吊帶另行過渡。杯體和壺口的首尾峰值 18.10 → 0 mm，吊帶 8.75 → 0 mm，全表面最大 0.1 mm。水壺最大單步 6.39 → 4.00 mm。原裝完整及 LOD1 的 101 個表面網格只檢出吊帶對壺、壺對捲邊兩組既有接觸。捲邊部分幀相交面對略增，未驗蒙皮專用物件。混搭卸杯，只驗同版表面資料和切回指紋。尚未併入 GLB、BLEND、FBX 或 Drive。

重跑時在 lining 的 qa/transitions 依序執行 ends.py、phase.py、fixed.mjs、compare_fixed.py、test.mjs 和 verify.py。水壺另跑 idle.py、Blender 背景 idle_bvh.py、preview.py 和上一層的 test-idle.mjs。Python 使用 -B，瀏覽器沿用 65083 與本機 8687 服務。固定鏡位原片由 fixed/progress.json 核對。清理只移除自動變焦初稿、舊截圖與試算暫存。
