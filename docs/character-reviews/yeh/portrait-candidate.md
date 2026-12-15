# 葉澄汐 · 20261215-yeh-portrait

## 2026-12-15 採用 Blush Release

使用者指定採用 `20261215-yeh-blush`。原裝為預設，原裝和混搭各有 BLEND、完整 GLB、LOD1，共用相鄰的 surfaces 目錄。以角色根目錄的採用索引核對六份模型。舊版 drape 的原索引留作快照，還原舊模型請用備份區 backup-index.json 的實際 Drive ID。

[目前採用版本](https://drive.google.com/file/d/15c9L5hhF53Fv0Rzgb1FXXr0Xa2T1I2lR/view) · [正式目錄](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o) · [同版驗證](https://drive.google.com/drive/folders/1iQhCAIFnMsnafOAhqS3eKvP_TOVv8MRT) · [舊版備份](https://drive.google.com/drive/folders/1HV7ORahDxm9PQTOFg8RLAhBcS-6IT8W_) · [掛載試播](http://127.0.0.1:8687/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=mounted%3Achr_protagonist_yeh_chengxi%3A20261215-yeh-blush)

四個 GLB 的動作順序和指紋一致，163 段、5,950 幀解碼通過。掛載試播已驗部署、奔跑、前跳、開包及四格。此版含七段後領修正，未納入 Blink 和 Fitted。原速美術、遊戲互動與 Unity Editor 待驗，無同版 FBX。下列先前版本紀錄保留當時狀態。

[27 視角試映](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/pilot.html) · [整合狀態](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/status.html) · [工作目錄](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/) · [前版 loop](loop-candidate.md)

採用版仍為 20261213-yeh-drape。新試映是 loop 原裝加眼神、笑口、頭部、髮束、服裝修正，使用 V3 的逐幀瀏海位置，僅載入試映所需的動作。原速動作尚未經使用者審閱。試映、分件證據及 loop 的 FBX 收據均不能替代本輪四檔回歸。

## 對照方法

依 [正面圖](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/hd/face/front_02_tpose.png) 與 [四視圖](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/hd/face/turnaround_03_4views.png)。檢視器以 Head 骨的當前世界矩陣乘逆綁定矩陣對齊相機，避免把 Idle_Art 的轉頭誤認成正面。固定視野 13 度、水平 0、±25、±45、±65、±90 度，搭配平視及 ±25 度，共 27 組。各組包含修前和試映兩張，核對[影像指紋](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/pilot-angles.json)與模型路徑。俯仰用來檢視前額、眼皮和下顎的連續性，缺少對位設定圖。近景會切到部分側馬尾。

- [下顎與頰線](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/shape/jaw.png)採眼眶、嘴角和耳根固定的局部位移。收窄下頰並抬高、前推頦點。完整 GLB 試算改動 17,286 個含拆點的頂點，最大 6.315 mm，休息姿勢沒有新增翻面。以同一份中性座標計算混搭偏移，保留顎寬差。基形法線用局部變換的逆轉置校正。
- [眼神與嘴型](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/gaze/README.md)重畫虹膜、調整眼線和牙面。單件試版正面上牙可見像素從 1,065 增至 1,209，閉口 MBP 三角度牙舌皆不可見，右眼閉合殘留一個眼部材質像素。O 口型中段仍露齒。最終以[四檔測試](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/faceaudit/README.md)另驗。
- [髮型四鏡](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/hairlook/after3.png)新增蜜金挑髮，頭骨固定。5,950 幀有 48 筆鄰髮接觸，限根側 0 至 12 圈。中央瀏海原試修上收 9 mm、前移 1 mm 後眉間仍出現[斷點](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/shape/pilot/0_0.jpg)，改為前移 8 mm 後[髮尖連續](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/shape/pilot3/0_0.jpg)。量化初版在六段 308 幀有 486 面次翻轉或退化，[第二版](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/hairlook/severity.json)在同樣樣本降至零。V3 從 loop 重算，對每個非退化來源面檢查法線方向。
- [服裝同鏡](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/costume/index.html)以四視圖正面格取樣，左袖、衣身、短褲和右背帶 sRGB 中位數距離分別由 23.4、20.0、28.7、84.6 降至 13.3、11.2、13.5、36.8。局部取樣不能代表全身一致。白衣局部補光仍需暗場檢視。

## 技術交付與清理

[執行順序](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/pipeline.py)先以原裝和混搭重新產生髮型及合併原生檔，再由 [quantize.py](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/quantize.py) 對 loop 的兩個髮件逐段重算。兩層表面解碼回讀後才更新 GLB 指紋。後續依序檢查 profile、動作切回、27 視角、四檔臉部、FBX 及封裝。須以實際成功收據為準。失敗保留工作檔，狀態頁和桌面通知顯示錯誤。

[首輪清理](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/cleanup-first.json)及[單件試版清理](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/cleanup-tests.json)移除 16 個試檔，合計 3,994,089,066 bytes。單件預演需先以保留的腳本重建，歷史圖片及收據保留。只在同版驗證和封裝通過後，才由 [cleanup.ps1](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/cleanup.ps1) 清除本輪另列的中間檔。

[後領局部測試](../../../Art/_incoming/20261215-yeh-loop/chr_protagonist_yeh_chengxi/qa/contact/local-verification.json)對七段各 277 幀只調接觸排，完整與 LOD1 的領片對背帶交會分別由 1,322 降至 126、1,119 降至 85 對。原有交會的 HairLock8 局部惡化，且逐幀調整尚未驗證連續性，未併入。仍須處理後領、包體及髮束，補互動、實機與原速審閱。未變更 Drive 或正式採用。


## 全動作回歸與領片試修

[外觀整合](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/status.html) · [三視角重錄](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/film.html) · [全量試修](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/contact/status.html)

第一次 V3 封裝在 chr_block 因細三角面量化失敗，影片工作隨之停止。單點位移無法同時保住所有鄰面，改由 [constrained.py](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/constrained.py) 聯合調整面內活動頂點。仍要求所有原本有面積的受影響三角面方向投影為正。該段 31 幀單獨重算及解碼一致，整批工作已重新啟動。請看各自收據確認成敗。

三視角和全量試修共用四檔驗證結果。前者要重錄完整 GLB、檢查每段表面雜湊、影片章節和雙循環、執行盲看介面測試。後者使用 [Loop 分區試修](loop-candidate.md#全量接觸與分件複驗) 作七段起點，另以 Portrait 自身兩層幾何逐幀檢查。其餘動作從原始座標求解，額外限制領片與滾邊接縫的交會數不得上升。新限制的 Loop 預演中，跳躍 31 幀完整及 LOD1 由 144、117 對降到 27、19 對，保留仍有穿插的樣本。試修只產生獨立預覽差值，不寫回採用資產、FBX 或原始影片。


## Portrait 模型回讀結果

[27 視角正式候選對照](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/angles.html) · [原裝與混搭檢視器](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/viewer.html) · [五種表情九視角](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/expression.html)

- [V3 表面](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/quantized.json)全 163 段、5,950 幀解碼核對完成。每幀在兩個瀏海網格內變更 1,724 至 1,750 點。試映使用的第 9、32 段表面與正式候選雜湊一致。原裝完整 GLB 的 SHA-256 為 afb4c2e7aa3bd22d11f8c242101ddfe56d9c307850724a3d25e8607c1e982f7b。
- [驗證收據](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/verification.json)核對原裝和混搭各 331 件，含各自的完整、LOD1、BLEND 和 328 個附檔。兩組 profile 各 0 錯誤、4 個範圍警告，動作時序無差異，網頁及 Blender 待機、跑步、切回一致。警告提醒結構檢查不能保證碰撞、接地、髮根、眼口適配與播放品質。事件表共 130 個事件。
- [表演曲線](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/performance/report.json)與[逐段對照表](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/performance/clips.csv)核對四檔各 9,291 條舊有曲線與採用版相等。162 段有雙眼轉視、表情與口型變化，Idle_Art 單幀全零。41 段沒有眨眼。兩側單眼閉合鍵均未寫入一般動作，九視角疊加屬人工設定的測試姿勢。
- [臉部複驗](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/faceaudit/results/audit.json)比對兩套 LOD1 與各自完整臉部。每套 216 組控制疊加，逆疊誤差上限約 0.000120 mm，所測平視 MBP 閉合無牙舌殘留。此數字只反映控制回歸。
- [表情檢視測試](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/expression-browser.json)與[水平俯仰測試](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/angles-browser.json)均通過。原裝完整與混搭 LOD1 各截五組九角度。仰視閉口可見黑縫，單獨前推下唇會讓 18 個面相對原姿勢轉向，未採用。[雙唇修正](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/mbp.py)分配 34% 給上唇、66% 給下唇，同步改動嘴內緣與唇色網格。四模型權重 0、0.25、0.5、0.75、1 均無新增退化或反向。[整段權重回放](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/mbp-replay.json)在原裝及混搭完整模型各 5,950 幀核對唇緣重合，3,678 幀帶有 MBP 權重，無新增翻面或退化。此階段只在表情頁右側試映，後續已獨立寫入 Seal。仰視與側面仍需對白審閱。
- 三視角影片、FBX 和全量領片試修各有獨立收據，不從模型回讀結果推定已完成。美術待驗、Unity 未實測、採用版未變。

## 封裝、影片與清理

[原速盲看](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/blind.html) · [三視角合輯](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/全動作三視角.mp4) · [影片驗證](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/reel-audit.json) · [FBX 回讀](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/freshness.json) · [封裝數量](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/package-check.json)

Portrait 原裝完整 GLB 對版通過。三視角合輯 163 章、5,950 幀、約 198.33 秒，全片可解碼。盲看測試驗證跳轉、變速、換段和錯誤雜湊會中止記錄，測試紀錄不算美術意見。封裝含 164 個 FBX、163 段表情資料和 130 個事件。來源與回讀相符，尚無 Unity 實測。以上只適用 Portrait。

[封裝後移除清單](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/cleanup.json)共 681 個檔案，路徑複查均已不存在。檔案大小合計 22,449,044,822 bytes，含硬連結，不能據此推算實際回收空間。保留重建來源、採用版、當前候選、驗收證據和領片工作的輸入。

## Seal 閉口與弱光試修

[閉口前後九視角](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/expression.html) · [Seal 模型](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/viewer.html) · [服裝光照](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/cloth.html) · [全量領片工作](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/contact/status.html)

- 兩份 BLEND 的 Viseme_MBP 共用唇緣各改 62 點，最大位移 2.606 mm。原裝其餘 69 個及混搭其餘 70 個臉部形態鍵不變。四份 GLB 只更新嘴唇及口腔的此口型位置和法線。回讀 62 點與 Blender 的位置差小於 0.000002 mm，法線向量差小於 0.00000003。[模型核對](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/verification.json)與[變更範圍](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/changes.json)。
- [四份 GLB 實際形態鍵重算](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/mbp-replay.json)各 163 段、5,950 幀，3,678 幀有 MBP 權重。相對 Portrait，嘴唇及口腔未新增翻面或退化。這項測試在綁定空間混合表情，不能判斷對白同步。兩組各測 216 個表情組合，右眼閉合仍見最多一個像素殘留。原裝完整和混搭 LOD1 仰視閉口截圖在 x 470–539、y 790–829 的 RGB 平均低於 60 的像素均由 61 降至 0。
- [光照量測](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/lighting.json)只調白衫、捲袖與內襯，三盞燈等比衰減時同步降低補光。關燈後變動區域的平均 RGB 由約 96.9 降至 1.4。正常光原裝有 11 像素差異，單色最大差 4，混搭相同。皮膚和水晶仍保留原發光。此補光邏輯僅在獨立 Three.js 試映生效，未寫入模型或引擎。
- Seal 共用 Portrait 的表面檔，不可原地修改。閉口試版沒有沿用 Portrait 的影片或 FBX 驗收。美術、後領與背帶、髮束與背包接觸、遊戲互動及 Unity 保留待驗。採用版維持 20261213-yeh-drape。

## Seal 同版交付與後領複驗

[Seal 交付狀態](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/delivery.html) · [原速盲看](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/blind.html) · [三視角影片](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/全動作三視角.mp4) · [Unity Generic 套件](../../../Art/_incoming/yeh-seal-unity/) · [同版收據](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/delivery.json)

原裝完整 GLB 的 SHA-256 為 6b956ac8c4d6533a2ba45e296bd98416385fa6f80115804f38e58799d4ddabf9。全片 163 章、5,950 幀已解碼，另驗 34 個雙循環及盲看操作。FBX 164 件、表情軌 163 件、事件 130 筆。直接解析 [Seal 基礎 FBX](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/fbx_lips-seal.json) 與 [Portrait](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/fbx_lips-portrait.json) 的 Viseme_MBP，五檔權重與各自 GLB 的最大偏差均為 0.000246 mm，唇緣與口腔接縫為 0。形態鍵全開的上下唇對應點最大三維距離從 4.113 降至 0.406 mm，仍有細唇線。此量測不包含 Unity 播放與對白同步。

[七段後領前後影片](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/rear.html) · [完整與 LOD1 試修檢視器](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/combined.html) · [逐段數據](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/final-check.json) · [瀏覽器回讀](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/combined-test.json)

開包、部署、待機、跳躍、倒地、翻滾與奔跑共 277 幀。領片及滾邊一起修正，再用相鄰幀插值試算，保留未增加接觸的結果。以檢視器解碼精度複驗時發現跳躍 F9、待機 F4 與 F6、倒地 F0 的接縫各增一對，已分別修正。七段整裝的領片及滾邊對背帶三角形交會逐幀加總，完整從 1,396 降為 0，LOD1 從 1,193 降為 0。兩層均無單幀接縫交會數增加。修前取樣最深處分別為部署 F29 的 1.327 mm 和開包 F9 的 1.035 mm。F0 起算，30 fps。相鄰幀修正差最大 2.7803 mm，見開包。未檢查幀間連續碰撞。

兩種精度各核對七段解碼後的資料雜湊並切回跳躍。影片用完整模型，整裝和拆件共 14 支，28 個峰值按鈕定位通過。七段試修及補光僅在獨立檢視器，未寫入 Seal 原裝、三視角合輯或 FBX。其餘 156 段沿用原裝，仍待[全量領片試修](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/../contact/status.html)另驗。髮束與背包、遊戲接觸、美術及 Unity 實測待驗。

[本輪退役清單](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/cleanup-rear.json)清除 30 支被取代的中間影片、兩張擷取圖和兩個舊比較頁。保留 final-fit 內七份差值與 14 支影片，舊進度檔僅供比對。重錄使用 final-oblique.mjs 和 final-isolated.mjs，另建輸出目錄以免沿用既有進度。重算用 final-check.py、combined.py、rear.py，瀏覽器測試用 test-combined.mjs 及 test-rear.mjs。

## 整齊版服裝與七段整合模型

[服裝和四視圖](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/cloth.html) · [一般檢視器](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/viewer.html) · [七段後領對照](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/rear.html) · [其餘動作背景進度](http://127.0.0.1:8687/Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/refined/status.html)

按使用者更新的要求，以服裝整齊、款式、配色、輪廓和細節辨識為準，保留自然皺摺與光照。沿用 Seal 的眼口、頭形與瀏海。從 13 件外層服裝和配件移除後加的曲率壓暗，保留原有頂點染色、紋理、錨徽、滾邊、縫線及內襯。移除衣身和兩袖的額外發光，Blender 同步移除相機補光。混搭的服裝索引順序與原裝相反，已改按實際款式核對。舊弱光展示及舊配色量測只供歷史追溯。

- [原裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/original/)及[混搭](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/mixed/)各 331 件。七段後領已寫入各自的 motion.bin 與模型雜湊，未使用播放時的額外位移程式。[逐幀解碼](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/verified.json)涵蓋 163 段共 5,950 幀。整齊版逐一核對兩組表面檔和上述解碼輸入為同一檔案，GLB 與 BLEND 分別驗證。請勿就地修改共用硬連結。
- [服裝與模型檢查](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/verified.json)及[換裝回讀](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/wardrobe.json)覆蓋原裝、混搭、兩層精度，各七段修正加拾取、切回跳躍共九次。掛杯、上衣卸下與替換、素體層、衣物層及還原皆通過。兩組 profile 各 0 錯誤與 4 個驗證範圍警告，時序及事件無差異。
- Blender 修正預覽啟動時掉色、掛杯重新出現、重新穿戴時原物件與代理重疊。[原裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/fixed/original-test.json)與[混搭](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/fixed/mixed-test.json)各測七段 277 幀加切回 31 幀。每段中間幀走時間軸，其餘直接呼叫內嵌更新函式。檢查 102 個原物件在代理啟用時隱藏，退出還原 19 個額外配件。最後一輪僅調整材質，重新開啟並檢查色層與內嵌程式相同，見[原裝材質](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/original-native.json)和[混搭材質](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/packed/tidy/mixed-native.json)。
- 163 段接觸第二輪由 watch-all.py 監管，第一輪輸入齊備後逐段讀取，完成後由 finish-all.py 另建 fitted 資料夾。以最終收據檢查剩餘接觸，不能從七段零交會推論其他動作。Seal 的影片與 FBX 僅對應前一版，整齊版尚待重新封裝、原速美術與 Unity 驗證。正式採用仍是 20261213-yeh-drape。

## Profile 輪廓與眼神

此試版模型與 FBX 已退役。下文記錄當時測試，動態臉頰修正見 Stable。

[原裝歷史清單](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/original-index.json)與[混搭歷史清單](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/mixed-index.json)接續整齊版的七段修正、Portrait 瀏海與挑髮及 Seal 閉口。維持髮型動態，這一輪調整下頰、下巴、瞳色與領巾。使用者確認原速美術尚未審閱。採用版維持 20261213-yeh-drape。

- [119 組同鏡比較](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/angles.html)使用頭骨校正的 Idle_Art，水平 17 角、俯仰 7 角。設定圖未涵蓋所有俯仰角。選擇試作位移的 72%，每檔調整 15,965 頂點，最大 4.702 mm。原生模型所有頭部形態鍵使用相同位移。雙眼改茶琥珀色，調整上緣及瞳孔，GLB 與 BLEND 影像指紋相同。
- [表情九視角](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/expression.html)以 Seal 和 Profile 對照兩種穿搭的五種表情。[組合檢查](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/face-results/audit.json)兩種穿搭各 216 組，LOD1 一致，歸零偏移低於 0.00012 mm。右眼閉合最多殘留 1 像素。[嘴型回放](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/mbp-replay.json)四檔各 163 段 5,950 幀，唇色與口腔未新增翻面或退化，接合偏差低於 0.001 mm。[曲線報告](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/performance/report.json)每檔對上 9,291 條既有曲線，新增單眼及顎寬控制未在原片自動演出。
- [服裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/cloth.html)保留平整色塊，領巾沿原幾何加深滾邊和中央結。LOD1 邊緣仍有鋸齒。[換裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/wardrobe.json)四檔各九次含拾取和切回。[整合核對](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/verified.json)記錄六份模型指紋。移除四份僅改領巾的試作 GLB，共 1,071,950,720 位元組，另清理 base.npy 和 profile.bin。保留重建程式及[試作指紋](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/../scarf/receipt.json)。
- 全量後領整合由 pack7.py 對 fitted 使用 Profile。請由[接觸工作頁](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/../refined/status.html)及[原裝 FBX 工作頁](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/profile/fbx.html)分別確認結果。前版影片無法代替本版原速審閱，Unity Editor 待驗。

## Stable 動態臉頰修正

Profile 靜態過關，但[逐姿勢檢查](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/../profile/skin-detail.json)發現四檔各有 21 組表情使同一個細長三角形相對整齊版轉向，包含 chr_talk_idle 的零起算第 49 幀。頂點為 6094、26304、25465。Stable 讓這三點共用平移量，距中心 1.6 至 9 mm 間平滑返回原曲線，試算最大差 0.459 mm。保留原瀏海、瞳色、嘴型、衣料與七段後領修正。

- [六檔指紋](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/verified.json)涵蓋[原裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/original/)及[混搭](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/mixed/)各自的 BLEND、GLB、LOD1。[動態臉頰](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/skin-detail.json)按兩種穿搭和精度分別讀取 163 段各 5,950 幀，合併重複權重後逐姿勢檢查改動區三角面。四檔相對整齊版法線內積小於等於零的筆數均為零。範圍限頭部表情形變，未測遊戲引擎內蒙皮。
- [嘴型](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/mbp-replay.json)、[表情](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/face-results/audit.json)、[曲線](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/performance/report.json)與[換裝](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/wardrobe.json)重跑。每套 216 組表情，右眼閉合仍有最多 1 像素殘留。四檔換裝各 9 次。測試以 qaReset 隔離已存的穿搭，正常開啟模型仍可記住偏好。
- [119 組比較](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/angles.html)、[五組表情九視角](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/expression.html)、[正常光、弱光與關燈](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/cloth.html)皆已重拍。119 組和三種光照在 Chrome 重測，連結均可開啟。低模領巾邊緣仍有鋸齒。
- 後領全量整合來源已由 Profile 改為 Stable，另見[接觸進度](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/../refined/status.html)。[三視角影片](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/film.html)與[FBX](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/stable/fbx.html)分開執行，完成狀態分別以新版盲看頁和 freshness.json、fbx_lips-stable.json 為準。Profile 舊包回讀通過，僅供追溯失敗案例。Stable 的 FBX 已核對，Profile 只保留腳本與證據。Stable 原速影片因進度檔重新命名失敗而中斷。美術待驗，Unity Editor 未測，未取代採用版。

## Peach 膚色修正

使用者指出 Stable 膚色偏離設定圖。獨立[新舊對照與色票](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/peach/index.html)以正面 T 姿勢圖為準，模型均取 Idle_Art。臉頰、下巴、頸部、胸口及兩前臂各取 10 × 10 像素的 RGB 中位數，按 sRGB、D65 計算 ΔE76，六區平均 19.66 降到 6.45。右側前臂仍偏暗。姿勢和光照不同，局部量測無法證明全視角一致。

[六份檔案指紋](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/peach/verified.json)涵蓋原裝、混搭各自的 BLEND、完整 GLB 和 LOD1。只改九種皮膚材質及頂點色，取消皮膚自發光，保留腮紅，頸部漸變至胸口。四份 GLB 對 Stable 排除這些顏色欄位後，文件與二進位內容一致。原生模型重新開啟核對色層及材質連線。119 組角度、三種光照、36 次換裝已回讀。結構檢查兩套各 0 錯誤、4 項範圍警告。移除 tone 試版。此分支未合入 Blink、全量後領或 FBX，原速美術待驗，正式採用未變。

## Blush 臉部與四肢明度

[全身與臉部比較](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/blush/index.html)以 Peach 上次提亮預覽為基準，並列完整 T 姿勢與四視圖。原裝 Idle_Art 同鏡位取樣，CIE L* 臉頰 85.56 → 86.08、下巴 83.38 → 83.89、前臂 83.94 → 81.34、腿部 85.51 → 82.98。臉頰保留局部紅暈，耳與頸部分開過渡。數值只代表這組光線與取樣區。119 組臉部角度另與未提亮的 Peach 模型對照。

[模型核對](../../../Art/_incoming/20261215-yeh-portrait/chr_protagonist_yeh_chengxi/qa/seal/blush/verified.json)涵蓋原裝與混搭各一份 BLEND、兩種精度 GLB。四份 GLB 與 Stable 的差異限皮膚頂點色、自發光與相關色彩範圍。兩份 BLEND 重開核對材質與色層。換裝共 36 次。保留 Peach 作比較，已更新採用索引，未另發行同版 FBX，美術待驗。
