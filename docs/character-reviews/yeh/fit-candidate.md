# 葉澄汐 · 20261215-yeh-fit

此版為歷史中間版本，原裝和混搭已清理，保留差異檔與量測。採用版仍是 20261213-yeh-drape。新檔承接[前一輪量測](review-20261215.md)。髮領與肢體接觸仍有未結項，本輪不替換採用索引。

[後續可播放版本與舊版重建說明](lining-candidate.md) · [檔案指紋](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/candidate-index.json) · [結構和時序](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/check.json) · [舊匯出收據](../../../Art/_incoming/yeh-d15-delivery/receipt.json) · [套件核對](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/freshness.json)

## 三段腳部修正

影片從左到右依序為原版斜前、新版斜前、新版兩側。沿用 30 fps、10 cm 地格、原點平面和相同曝光。原始幀與影片索引分開計算，拾取 F10 為片段第 9 號取樣。採用版待機最低約 −3.84 mm，試修取 −3.8 mm 為地面參考，保留有意抬腳、首尾、道具事件和手部軌跡。

|片段|最低外底修前 → 修後|兩膝最大位移|三視角長度|
|---|---:|---:|---:|
|[拾取](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/compare-47.mp4)|−78.54 → −3.85 mm|80.65 mm|24 幀|
|[部署](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/compare-6.mp4)|−34.32 → −3.85 mm|28.48 mm|49 幀|
|[投珠](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/compare-27.mp4)|−39.72 → −3.85 mm|33.72 mm|29 幀|

使用 Drive 參考庫 OpenStax Anatomy and Physiology 第 9 章的膝屈伸與足踝方向定義，並對照 humanoid_motion_library/game_actions.md 的拾取事件、部署重心。依同版每幀髖膝踝位置及兩節骨長反解，保留踝部世界旋轉，以原蒙皮權重傳遞變換至逐幀表面。原來整體上移的試算未使用。三段的[102 幀骨架重讀](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/leg-review/native.json)顯示雙手位置差為零，六個腿部關節對 GLB 目標的最大誤差 0.004 mm。三段修改均不涉及上身。完整與 LOD1 保留 163 段動畫定義、事件及其餘曲線，改寫 18 條腿部旋轉軌。原裝 331 檔相較 integrated 共 10 檔改變。

[逐段回歸](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/regression.json)按主影響骨將 Body surface 三角形分組，三頂點同組才計入。第一輪拾取右腿對雙臂的交會面對總數 451 → 1,745，右膝繞髖踝軸平滑外轉最多 6° 後降至 0。雙腿仍有 18,396 組，原為 20,217 組，少數幀增加。部署左腿對雙臂仍有 3,132 組。這是跨幀累計面對，不是穿入深度。未含跨分組接縫、手套與衣件。需先處理兩腳重疊和部署左臂接觸，並用遊戲物件複核掌心位置。固定相機抽看了三段最大下沉位置，新版鞋底已接近地格，拾取側面兩靴仍互相遮擋。

## 臉部、紙娃娃與衣髮

- [顎寬受光](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/face-review/light/README.md)在兩款 GLB 的四個頭部圖元加上顎寬法線增量，解決窄顎黑臉。補丁試版 16 組同鏡對照與烘焙參照最大色階差 1/255。合併後保留完整法線資料。新候選無須另載 jaw.js。
- [純服裝分層](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/wardrobe-review/README.md)補回 9 個節點。[雙袖與滾邊](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/wardrobe-review/sleeve/README.md)恢復完整索引，LOD1 為 455,804 三角形，完整檔 724,138。袖面原有拉伸和短褲斜袋摺疊仍需檢查。檢視器切換衣物時已按來源重新建立材質。
- [混搭試版](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/mixed/receipt.json)用顎寬 0.05、上衣異色和卸杯。資料夾內有獨立的 328 份表面檔。BLEND 重開後測待機、拾取、部署、投珠、開包、前跳六個取樣，顎寬、卸杯與上衣異色均保持，[執行紀錄](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/combined.log)。原生檢視時先用 Yeh_review.py 選動作，再啟用 Yeh_motion_preview.py 和套用 Yeh_wardrobe.py 的混搭設定。此處只驗指定預算組合。
- [髮領全量試修](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/hair-review/flounce/narrow/README.md)縮窄版 5,950 幀中領片或滾邊對頭髮交會由 4,656 降至 3,344 幀，但有 46 幀新交會，倒地第 26 號取樣新增約 2.016 mm 穿入。未合併領片或 HairLock5 試算，沿用 integrated 原衣領及髮件。

## 格式與交接

[核對清單](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/package-check.json)含 164 份 FBX、163 份表情附檔、130 個事件。新 GLB 匯出後由 Blender 回讀 121 骨及全部動作。Windows 長路徑導致首次只完成 69 份表情檔，套件改放 yeh-d15-delivery，再補 94 份。保留[原收據](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/export-original/receipt.json)與[路徑調整紀錄](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/relocation.json)，核對每個檔案雜湊後只調整模型和來源路徑及對應收據雜湊。檢查 163 段時序無缺漏，Idle_Art 依 FBX 工具規則延長單姿勢一幀。

[物理設定](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/physics-settings.json)和[事件表](../../../Art/_incoming/20261215-yeh-fit/chr_protagonist_yeh_chengxi/qa/event-table.json)需遊戲端接入。FBX 只承載骨架，沒有同版表面快取或即時換裝求解。Unity Editor 實測、互動輸入與取消、坐騎及道具接觸、全片原速 BOTW-1 美術裁定仍待完成。未調整蹲滾 92 幀與規格 20 幀的差異。

[修正腳本](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/leg-review/)取用前版 qa 內的指紋和工具。重建須在另一個空白工作目錄重新指定輸出位置，避免覆寫現有試算。由 Blender 執行 bake.py 與 cross.py，Python 執行 copy_inputs.py、build.py、integrate.py，Blender 執行 native.py。validate.py 比對曲線與接觸。最終工作目錄已由 trial 移到 candidate。既有驗收證據保留原路徑。
