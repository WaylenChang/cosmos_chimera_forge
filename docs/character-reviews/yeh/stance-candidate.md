# 葉澄汐 · 20261215-yeh-stance

中間版本已清理。驗證影片與重建差異仍保留。此版沿用[上一輪 fit](fit-candidate.md)的顎寬、穿搭與接地修正。採用版維持 `20261213-yeh-drape`。後續的[內襯修正](lining-candidate.md)已將開包左肩的白衣暗點獨立處理。這一輪集中檢查拾取、部署和兩束鬢髮。

[後續可播放版本](lining-candidate.md) · [檔案指紋](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/candidate-index.json) · [時序和結構](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/check.json) · [動作軌變更](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/body-pass.json) · [Blender 回讀](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/pickup/native-stance.json)

[自動更新的匯出與影片進度](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/status.html)顯示各片完成狀態與播放器連結，失敗時本機彈窗通知。轉錄以同一瀏覽器工作階段逐幀取得三個視角，按 30 fps 編碼，匯出檔檢查幀數、速率與 SHA-256。原速美術裁定另列。

## 拾取與部署

[拾取影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/compare-47.mp4) 24 幀、[部署影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/compare-6.mp4) 49 幀。由左至右依序為前輪斜前、此次斜前、兩個側面。

| 片段 | 指定三角面對交會總數，fit → stance | 保留項目 |
| --- | --- | --- |
| 拾取 24 幀 | 左右腿 18,396 → 0，靴 28,901 → 0，襪 22,783 → 0 | 首尾、手部軌跡和拾取事件 |
| 部署 49 幀 | 左臂皮膚對腿 3,132 → 0，指定九組皆為 0 | 左手套、雙腳外底和事件 |

[拾取表面量測](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/pickup/tailored.json)與[部署逐組範圍](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/deploy/README.md)均按取樣幀累加面對。交會數不能換算成穿透深度。兩段的骨架共改 12 條旋轉軌，動作的時間軸和事件維持不變。

- 拾取以兩節腿骨反解固定腳踝路徑，依起訖站姿保留左右順序，再鬆弛腰片並帶動口袋和細節。最低外底約 −1.95、−2.38 mm。正面看膝蓋向外打開，仍須判斷蹲姿重心和手掌與道具的距離。
- [邊長量測](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/pickup/edges-tailored.json)限第 9 號取樣有移動端點且起始長度超過 1 mm 的邊為準。腰片峰值由 8.45 倍降至 6.14 倍。身體超過兩倍的邊次由 1,391 增至 1,480 須追查。起始手套與短褲的 98 對也仍在。
- 部署保留腕部與踝部目標，使用肩肘軸區分肩縫與自由袖口。左袖局部邊長相對 fit 同幀為 0.73–1.19 倍。左臂與腕帶仍有 260 對，fit 為 1,554 對。縫合處接觸、抬臂輪廓和手物接觸仍待判讀。

## 鬢髮與衣領

[第三輪量測](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/fringe/r3/summary.json) · [參數與範圍](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/fringe/r3/README.md) · [整合回讀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/fringe.log)

[同鏡對照](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/fringe/r3/same-view.png)由左至右為原版、第一輪與第三輪。新版髮尾較短且尖，會露出後方棕色髮尖。保留兩束內側鬢髮各 154 個根部頂點。髮尾最大位移 35.45、38.42 mm。七個對象包含領片、滾邊、內領、兩條背帶、上衣和領巾。163 段共 5,950 幀，fit 有 4,659 幀交會，最深取樣為野炊第 23 號取樣的 3.516 mm。第二版剩格擋第 19 號取樣。第三版在完整與 LOD1 都為零。拾取和部署變動的表面未包含這七個衣件或十束鄰髮，頭骨曲線不變。

十束鄰髮在完整模型的交會幀由 5,790 降至 5,765，沒有新增配對幀，但面對數由 1,418,290 增至 1,421,084。需另看髮束層次、長度與遮擋。此測試未涵蓋其他髮件對後領及背包的全部組合。

### 斜背近景

[野炊 60 幀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/hair-39.mp4)和[撫摸 61 幀](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/hair-16.mp4)均以 30 fps 編碼。左兩格為 fit，右兩格為 stance，各取兩側斜背。

[野炊修前](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/fringe/fit-39-023.jpg)與[修後](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/fringe/stance-39-023.jpg)在第 23 號取樣都有肩部破面。兩個相機方向按 5 mm 格距做正交射線抽樣，左肩深色區主要為 Charcoal cropped tank，右肩膚色為 Body surface 的軀幹皮膚。此定位只含有 _SURFACE 屬性的部件，未精確重建透視或配件遮擋。後續須連同白衣肩縫、袖根、背心和軀幹一起檢查。

[肩部試算](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/README.md)另存於驗證目錄，未寫回候選。第一輪 60 幀兩鏡取樣由 6,134 降至 469，但有 57 個面幀的法線與原版夾角超過 90°。第二輪將涉及的十個三角面依共享頂點分組，組內每一幀一起平移，保留首尾。[斜背對照影片](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/compare.mp4)左兩格為 stance、右兩格為第二輪。第 23 號取樣左肩仍可見小黑點與袖根摺痕，右肩大塊膚色已遮住。相同測法的法線異常歸零，出露取樣仍為 469，最大變位 26.22 mm。上衣長度至少 3 mm 的邊仍有 0.68–1.66 倍的伸縮，不能以此認定衣物通過。[第二輪數據](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/safe.json) · [兩束鬢髮對修改區域的檢查](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/safe-hair.json)

[肩部接觸回歸](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/shoulder/clearance/README.md)另查 60 幀的衣身、袖根、背帶、領片及背包。完整模型的衣身對內搭從 47,461 對降至 23,039 對，但右袖與皮膚有單幀增加 98 對，仍須檢查這些局部增量與袖根外觀。

## 格式和驗收範圍

本輪自 fit 的 331 檔中更動 8 檔，含兩份 GLB、BLEND、兩段各兩份表面資料與 motion.json。保留先前的投珠修正。完整和 LOD1 的 profile 為 0 錯誤、4 項檢查範圍警告，時序與軌道差異為零。前輪量測與本輪回讀分開記錄。

[檢視器切換](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/lod-switch.json)以待機第 14 號取樣與開包第 29 號取樣，依序載入完整、LOD1、完整三次。曝光 0.85，可見網格均為 177，繪製三角面依序 724,138、455,804、724,138。兩鏡切回完整後[解碼的截圖像素](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/lod-diff.json)與首次相同。開包背面在 [LOD1](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/lod-switch-lod-back.jpg) 左袖內側仍見數個[完整模型](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/lod-switch-full-back.jpg)沒有的暗點。未驗遊戲端連續距離切換。

[混搭指紋](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/mixed/index.json) · [設定收據](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/mixed/receipt.json) · [Blender 重開紀錄](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/combined.log)

微調顎寬 +0.05、上衣 alternate、水壺 off。兩份 GLB 保留原裝 163 段動畫定義和逐幀資料索引，328 份附檔按 SHA-256 複核。打開混搭 BLEND，切換 9、47、6、27、0、118 號動作並啟用表面預覽，再套用衣裝。六段都保留顎寬鍵值、變色材質和隱藏水壺。這只驗證指定組合。

[Generic FBX 舊收據](../../../Art/_incoming/yeh-s15-unity/receipt.json)保留當時完整 GLB 的匯出證據，舊 FBX 與形態附檔已清理。[逐檔核對](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/package-check.json)包括 164 份 FBX、163 份表情附檔及 130 個事件。[同版檢查](../../../Art/_incoming/20261215-yeh-stance/chr_protagonist_yeh_chengxi/qa/freshness.json)通過，Blender 回讀 121 骨與 163 段時序，Idle_Art 單姿勢延長一幀，無遺漏或多出動作。FBX 未攜帶逐幀布料資料，物理設定和事件仍需遊戲端接入。

未變更採用索引。保留原速多角度美術審閱、蹲滾 92 幀與規格 20 幀差異、遊戲輸入與取消、道具及坐騎接觸、即時解算和 Unity Editor 實測。
