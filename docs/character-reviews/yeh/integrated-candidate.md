# 葉澄汐整合候選 · 20261213-yeh-integrated

[20261215-yeh-fit 新候選](fit-candidate.md)已修正窄顎黑臉、衣件分層、低模袖片與三段接地，重建 FBX 和混搭包。正式採用未變。

[2026-12-15 接續複驗](review-20261215.md)已補全量髮束接觸、換色修正、接地及事件對照。髮束與拾取接觸仍待修，維持原採用版。

本機候選已完成模型、表面、動作與匯出格式的回讀。Drive 正式採用版為 `20261213-yeh-drape`。本輪改動最明顯的是後背領片變短。後領外觀、全動作美術裁定及遊戲互動仍待驗收。

[原檢視器開啟候選](http://127.0.0.1:8687/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local%3Achr_protagonist_yeh_chengxi%3A20261213-yeh-integrated) · [後領修前後影片](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/後領斜背對照.mp4) · [163 段三視角合輯](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/全動作三視角.mp4) · [逐段影片索引](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/動作複驗.html)

## 交付

| 用途 | 檔案與範圍 |
|---|---|
| 原裝 | [完整模型、同版 LOD1、BLEND 與 328 個附檔](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/candidate)。共 331 檔，10,183,423,077 bytes。模型和附檔按相對路徑一起使用 |
| 編修與試穿 | [可編輯混搭 BLEND 與兩款 GLB](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/mixed-delivery/models)。顎寬 +0.05、上衣異色、杯具卸下。這組試版透過本機目錄連結共用候選表面檔，搬移時需一併帶走 surfaces |
| Unity Generic | [Assets 和回讀收據](../../../Art/_incoming/yeh-d13-delivery)。1 個模型、163 個骨架動作 FBX、163 份 .morph.json、兩個 Editor 匯入工具、事件表與物理設定記錄 |
| 指紋與驗證 | [交付收據](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/交付收據.json) · [331 檔逐檔 SHA-256](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/candidate-index.json) · [完整與 LOD1 結構及時序](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/delivery-check.json) |

## 按工作項目複驗

| 工作 | 本輪證據 | 驗收邊界 |
|---|---|---|
| P0-1 基準 | Drive 與本機兩個主檔雜湊相同。328 份本機附檔逐一比對 Drive 登錄的 manifest。隔離複製自空目錄開始，另用原檢視器在曝光 0.85 比對待機、跑停、翻滾、部署、開包、向前跳及倒地。[基準](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/baseline.json) | 凍結原始 163 個 ID、幀範圍、臉部提示與事件出處。遊戲取消和接回需實際場景 |
| P0-2 臉部 | 映射 Head surface 網格，從同版 BLEND 的 Basis 與單眼形態還原頭、左右眼及眉的 Wink。對原動作補零權重，完整和 LOD1 的臉部稽核均為 0 錯誤。顎寬 −0.05、+0.05 和歸零有數值測試，1,399 個頭部頂點移動，最大 1.404 mm。兩端與 Blink、Viseme_A 疊加的最大位置誤差約 0.00012 mm。[原生疊加測試](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/jaw-test.json) · [近景與視線口型測試](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/face-replay.json) | 近景包含左右單眼、口型、視線和側面。特殊妝髮或不同臉型的所有組合仍待美術複驗 |
| P0-3 穿搭 | 120 個分件歸入 21 個槽。shorts 接回 Body surface 遮罩。取下背包時杯具與掛件隨之隱藏，取下髮組時髮帶與星形髮夾隨之隱藏。檢視器實測原裝、卸包、卸髮、卸短褲、異色上衣與卸杯、重裝的可見圖元數依序為 177、156、137、165、173、177。最後逐件幾何及材質物件與原裝一致。[實際骨骼權重與宿主](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/wardrobe-bindings.json) · [切換及還原](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/owner-runtime.json) | 本輪替換款使用同版裁片與異色材料。不同拓撲服裝仍需重新建立表面對應與碰撞資料 |
| P0-4 後領 | 收短後背自由邊，保留前襟與領口，局部避讓白衣、背帶及其包邊。取出包殼和活動包蓋的深度圖獨立檢查。浮點試算後第一次讀回發現破防第 34 號取樣仍穿入 2.089 mm，約在片段 1.133 秒；修正含鄰幀過渡的 13 段後再次讀回。合併未改動片段與重驗的 556 幀，共 5,950 幀。後領指定射線與包殼包絡取樣最大穿入均為 0 mm。[首次量化回讀](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/quantized-contact.json) · [13 段複驗](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/quantized-recheck.json) | 六動作影片可看後領、白衣、帶面和提把。數值覆蓋指定領面射線和包體包絡；另從同版背包辨識出活動提把的 475 個頂點與 942 個三角面，核對包蓋骨權重。5,950 幀逐幀比對提把、後領與飾邊，三角面交會 0 組，取樣深度最大 0 mm。[提把複驗](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/handle-contact.json)。髮束與所有內襯三角面的全域接觸仍待驗。後片輪廓改變需美術採用 |
| P1-1 整合 | 同一來源派生混搭。GLB 的顎寬烘入對應基形，形態目標與動作仍可疊加。原生混搭 BLEND 重開後確認顎寬、杯具和上衣，啟用待機表面代理後再驗材質與隱藏狀態。[混搭收據](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/mixed-delivery/receipt.json) | 可播放的是這套預算動態、色款與已測卸件。來源 BLEND 的衣料及碰撞修改器在 viewport 和 render 均停用。移除背包後的衣料重新受力、不同裁片即時碰撞與任意混搭尚未驗收 |
| P1-3 全動作 | 逐 ID 比對 43,844 條原動畫通道的插值、時間與既有數值。163 段均保留。採用版 GLB 的動作缺少事件欄位，依同版 BLEND 的標記及資料還原 104 段共 130 個事件，分列原始幀與片段相對時間。三視角 30 fps 影片合計 5,950 幀、198.33 秒，逐檔檢查幀數和速率。[事件表](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/event-table.json) · [動畫比對](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/motion-regression.json) | 原速影片與 14 張取樣圖已備妥。全 ID 接觸表抽看了早中晚姿勢。正式逐段原速美術簽核、遊戲輸入取消、互動物件和觸發時刻仍待驗 |
| P2 格式 | 完整模型 724,138 三角形，LOD1 為 450,960，減少 37.7%。LOD1 保留臉部、骨架、動作與表面頂點對應，在同一檢視器依序重載完整模型、LOD1 和完整模型，以待機正面與開包斜背兩鏡比較。切回兩張畫面均逐像素還原。[切換結果](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/lod-switch.json)。兩款 GLB 共用 profile 和時序檢查為 0 錯誤、4 警示。Generic FBX 已在 Blender 重匯並核對 121 骨及 134 個蒙皮網格，形態曲線另以帶指紋的 sidecar 匯出。[Unity 收據](../../../Art/_incoming/yeh-d13-delivery/receipt.json) · [物理設定](../../../Art/_incoming/yeh-d13-delivery/physics-settings.json) | LOD1 保留頂點與動畫資料，本輪收益是降低繪製三角形，GLB 檔案較大。FBX 骨架動作以外的表情需匯入 sidecar；換裝、網格逐幀衣料及即時物理需遊戲端處理。Unity 編輯器實測待辦 |

## 美術與遊戲待驗

- 12 段代表動作另量了原始座標系的雙靴外底。待機最低約 −3.8 mm，部署最低約 −34.3 mm，跳躍雙腳離開原點平面的最高值約 347.5 mm。部署應優先進遊戲比對地面、角色膠囊與腳底接觸。詳見[逐段外底高度](../../../Art/_incoming/20261213-yeh-integrated/chr_protagonist_yeh_chengxi/qa/sole-height.json)。

- 開包時可從背後讀到包體移離身體。第 16 幀的斜前與斜背圖可見手和包帶。握點是否全程貼合仍需近景與遊戲道具對位。
- 翻滾、倒地與起身都有可辨認的身體高低變化。向左、向右、向前及向後跳的取樣剪影接近，需用固定地面和共用相機檢查移動方向、落地與接回。
- 騎乘待機和跑動缺坐騎。手冊、釣魚及多段持械動作缺對應道具。角色姿勢可見，手掌接點、雙手相對握距與物件觸發保留待驗。
- 後領縮短後，開包時外露白衣面積較大。六動作修前後影片應一併作為是否採用此裁片的依據。

2026-12-14 已將兩部影片、候選檔案索引、事件表、穿搭掛載表及結構檢查報告同步至 [Drive 候選驗證夾](https://drive.google.com/drive/folders/1uCkW0z_8r9v-S1j8hqAYJerCvquyzspG)。六份檔案的 Drive SHA-256 均與本機相符。候選模型與 Unity 套件保存在本機，Drive 採用索引仍指向 `20261213-yeh-drape`。
