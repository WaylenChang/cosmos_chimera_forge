# 葉澄汐 · 20261215-yeh-loop

[本機檢視](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/viewer.html) · [原裝](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/../candidate/) · [混搭](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/mixed/models/) · [核對結果](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/verification.json) · [FBX 工作狀態](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/fbx.html)

本機候選。以 [lining](lining-candidate.md#待機水壺) 為輸入，將待機水壺、壺口與吊帶的預覽修正寫入原生表面資料。採用版仍是 20261213-yeh-drape。未改 Drive，也未合併野炊肩部或跑步相位試算。

## 資料與驗證

- [建置紀錄](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/build.json)與[原裝索引](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/candidate-index.json)、[混搭索引](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/mixed/index.json)記錄兩組各 331 檔。每組僅兩個 GLB 的 reviewSurface.sha256[9]、surfaces/9.bin 與 surfaces/motion.json 內容改變。保留 163 段、5,950 幀、130 個事件。原始 BLEND 檔各自獨立複製，內嵌預覽按相對路徑讀同層 surfaces，需連同檔案夾保留。
- **共用檔案請勿原地寫入。** 原裝與混搭共用 328 個表面硬連結，其中 325 檔也與 lining 相連。9.motion.bin 內容未變，loop 另有副本。依檔案身分核對共用檔，新寫檔核對 SHA-256。重建和複查用 [build.py](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/build.py)、[verify.py](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/verify.py)。[清理收據](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/cleanup.json)包含四個檢視用暫存。
- 原裝 chr_idle 的 F0–5 已修正，F6–60 逐位元保持原樣。水壺與壺口首尾最大差 18.10 → 0 mm，吊帶 8.75 → 0 mm，其餘全表面峰值 0.1 mm。對應[量測](../../../Art/_incoming/20261215-yeh-lining/chr_protagonist_yeh_chengxi/qa/transitions/idle.json)輸出指紋。混搭卸杯，不能由混搭頁判斷杯體外觀。
- [原裝](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/check.json)與[混搭](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/mixed-check.json)各 0 錯誤、4 警告，完整與 LOD1 的時間和軌道時序無差異。四版以一般網頁載入器執行[待機、跑步、待機](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/browser.json)，重新解碼均符合新指紋，無需臨時試修按鈕。[原裝畫面](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/original-full.jpg) · [混搭畫面](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/mixed-full.jpg)。
- Blender 各以原生腳本執行相同輪替，待機取 8 幀、跑步取 3 幀，驗首尾座標、換裝可見性、臉部基形與切回，見[原裝](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/blend-original.json)和[混搭](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/blend-mixed.json)。初測曾誤要求原裝 BLEND 有 QA_JawWidth。依 character_variant.py 的來源規則，原裝保留 Basis 和兩個單眼眨眼鍵，產生混搭才加顎寬鍵。修正測試後兩組皆通過。
- [背景工作](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/job.py)另輸出 yeh-loop-unity。進度與成敗看[工作頁](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/fbx.html)和[紀錄](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/fbx.log)，不能沿用 lining FBX 收據。FBX 未帶逐幀表面，水壺在引擎內仍須即時物理。保留完整原速盲看、實際互動與遊戲切換、蹲滾時距、衣物接觸及 Unity 驗收。前輪合輯的待機仍是舊資料。

## 同版三視角與盲看

[新版原速盲看](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/blind.html) · [三視角合輯](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/全動作三視角.mp4) · [逐段清單](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/motion-review/progress.json) · [合輯驗證](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/reel-audit.json)

以本版原裝完整 GLB 重錄 chr_idle 的 61 幀。[來源驗證](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/reel-sources.json)逐項比較 GLB JSON 和整個二進位區塊，僅第 9 段表面指紋改變。另 162 段各核對編號、樣本數及影片 SHA-256 後與 stance 共用硬連結，不可原地改寫。新版 163 章、5,950 幀，198.333 秒，已完整解碼。混搭和 LOD1 不在這份合輯內。

盲看依模型指紋分開儲存。依三套動作規格一致的 loop 設定，[34 段循環](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/cycles/index.json)改為連播兩輪，保留每輪的首尾樣本，總計 3,724 幀，兩輪每一格的解碼結果均一致。合輯仍每段只放一輪，合輯時間與盲看時間分開。跨輪的重複端點不代表遊戲控制器的實際取樣方式。檢視時先寫第一眼意圖、主動側與方向，再揭示名稱、骨架幀和事件，逐欄記判斷與觀察，交叉核對參照片段。

[瀏覽器測試](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/blind-test.json)使用隔離的測試模式，驗證跳轉、變速、換片、影片指紋錯誤、只播一輪均不能代替完整紀錄。填完五欄和參照只計填寫進度，不構成美術採用。使用者確認尚未審閱，保留美術待驗。重建順序為 rebuild.py、film.mjs、reel.py、movieaudit.py、cycles.py、prepare_review.py、cycle_ui.py、blind.py 與 test-blind.mjs。對應工作目錄為本版 qa。

## 接觸複驗

[自動更新狀態](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/status.html) · [七段校準](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/sample-summary.json) · [量測程式](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/scan.py)

完整及 LOD1 均從本版載入實際三角面、骨架與表面。待機、開包、部署、跑步、跳躍、倒地、翻滾各抽片段第 0、2、中間和最後幀，每種精度 28 幀。35 件頭髮對領片、滾邊、內領、背帶及其附件、上衣、領巾和背包做三角面交會測試，另查領片、滾邊對其他受測物件。只對通過邊閉合篩查的髮束，取障礙物交會面頂點，沿三個方向都判在內部時才記到最近髮面的距離。無法由此推論整面最大穿深或鏡頭可見性。

校準時兩種精度的最深取樣都在 chr_jump 第 2 幀，約 0.067 秒。完整模型為包體頂點 3743 進入 HairLock5 約 10.003 mm，LOD1 為頂點 3677 進入 HairLock7 約 7.865 mm。全量工作另核對每段兩層二進位及解碼指紋，並要求校準片段抽樣一致。此處未將活動提把獨立分組。


[交會位置](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/strap-locations.json)回查了所有校準樣本中的領片與背帶交點。完整模型共 17 個側別與幀的組合、136 對三角面，LOD1 共 16 個組合、127 對三角面。按原裁片 112 排、每排 11 列、雙層的編號，交會涉及後側且集中在第 9、10 列（由 0 起算）。先前整合版的 0 mm 僅代表指定方向的頂點取樣，不能否定本次面對交會。

### 後領試修與同版交付

- [縮短領片](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/trim-summary.json)測了 1 至 6 及 8 mm，均無改善。沿厚度方向平滑外移 1.5 mm 在 28 幀校準中清掉了背帶本體與領片的交會，但[七段全幀回驗](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/lift-verification.json)推翻了放行判斷。每種精度各 277 幀，完整模型左右背帶合計 1,322 → 138 對，LOD1 為 1,119 → 97 對。兩種精度均有 8 幀新增髮片與滾邊交會、2 幀新增髮片與領片交會。未合入。
- [FBX 同版回讀](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/freshness.json)與[封裝核對](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/package-check.json)已通過。Generic 121 骨、164 個 FBX、163 份表情資料、130 個事件，163 段時序均對版。Idle_Art 單幀延長。此收據僅覆蓋 loop 原裝，未含後續外觀改版與 Unity 實測。

### 全量接觸與分件複驗

[逐段彙總](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/summary.json)已核對 loop 原裝 163 段、每層 5,950 幀，35 個髮件中有 34 件通過邊閉合篩查。完整模型 3,856 幀及 LOD1 3,749 幀至少有一項受測交會，包含縫合與固定接觸。領片及滾邊對背帶本體、凸邊等共 32,280 對和 30,052 對。完整模型最深取樣為 chr_jump F2 的 HairLock5 與包體，10.003 mm。LOD1 最深取樣為 chr_item_use_self F27（0.900 秒）的 HairLock8 與包體，11.073 mm。

[提把拓樸](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/handle/check.json)依建模來源的兩個閉合島辨認皮革弧和包邊。完整 942 面，LOD1 696 面。以 [GLB 骨架和 pack.bin](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/handle/result.json) 逐點核對七段 277 幀，兩種精度位置差最大 0.000326 mm。兩層皆有 28 幀提把和髮件交會。完整最深取樣為部署 F21（0.700 秒）HairLock8 的 5.661 mm，LOD1 為跳躍 F4（0.133 秒）HairLock6 的 9.178 mm。[傾角試驗](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/handle/arch.json)往負方向轉 20 度雖使幀數降到 23，但增加包身交會且局部邊長變形，未合併。

[七段 30 fps 斜背影片](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/collar-review.mp4)上排整裝、下排只留衣件與背帶，左側原版、右側試修。共 277 幀約 9.23 秒。順序為部署、待機、跑步、跳躍、開包、倒地、翻滾。整裝時帽子會遮住部分細節，需對照下排。[核對紀錄](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/collar-review.json)及[逐幀座標差](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/smooth.json)同屬 loop。已刪除先前固定世界鏡位的 7 個試片，保留檔案指紋。

- 分區按領片法線、切線及徑向調整，保留領片與滾邊的連接。部署 F28 加入局部徑向位移。跳躍 F4 另修右背帶 24 個頂點，名義幅度 0.6 mm。
- 按相鄰幀平滑後，重新檢查兩層三角面，無法通過時退回該幀原試修值。領片、滾邊對背帶及其附件，完整模型 1,396 → 0 對，LOD1 為 1,193 → 0 對。待機及跑步的試修首尾位移一致。相鄰幀最大額外變化 3.2311 mm。
- 領片對自身滾邊在 41 幀交會數增加，單幀最多增加 44 對。此版本只供對照。Portrait 另加接縫不得增加的限制，保留未修完的接觸並分開計數。此處的零交會不涵蓋包體、頭髮、所有動作或 Portrait。


[斜背逐幀檢視](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/review.html)可直接跳七段及前後逐幀，三次瀏覽器測試均通過。另對提把沿包蓋平移做[粗測](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/handle/slide-results.json)。向後 12 mm 在兩種精度都從 28 降到 23 幀，沒有新增交會髮件與幀組合。但在[原有接觸幀的深度細測](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/handle/fine-depth.json)中，完整模型峰值由 5.661 升至 6.066 mm，LOD1 由 9.178 降至 6.398 mm。1 和 2 mm 的方案無法降低這些取樣的交會幀數。較大位移會轉移到其他髮件，未採用。
