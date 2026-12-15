# 葉澄汐｜第二階段交接（2026-12-15）

## 2026-12-15 採用 Blush Release

使用者指定採用 `20261215-yeh-blush`。原裝為預設，原裝和混搭各有 BLEND、完整 GLB、LOD1，共用相鄰的 surfaces 目錄。以角色根目錄的採用索引核對六份模型。舊版 drape 的原索引留作快照，還原舊模型請用備份區 backup-index.json 的實際 Drive ID。

[目前採用版本](https://drive.google.com/file/d/15c9L5hhF53Fv0Rzgb1FXXr0Xa2T1I2lR/view) · [正式目錄](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o) · [同版驗證](https://drive.google.com/drive/folders/1iQhCAIFnMsnafOAhqS3eKvP_TOVv8MRT) · [舊版備份](https://drive.google.com/drive/folders/1HV7ORahDxm9PQTOFg8RLAhBcS-6IT8W_) · [掛載試播](http://127.0.0.1:8687/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=mounted%3Achr_protagonist_yeh_chengxi%3A20261215-yeh-blush)

四個 GLB 的動作順序和指紋一致，163 段、5,950 幀解碼通過。掛載試播已驗部署、奔跑、前跳、開包及四格。此版含七段後領修正，未納入 Blink 和 Fitted。原速美術、遊戲互動與 Unity Editor 待驗，無同版 FBX。下列先前版本紀錄保留當時狀態。

## 2026-12-13 整裝 Release 歷史紀錄

[葉專屬待辦](release-plan.md) · [全角色共用待辦](../shared-plan.md)

[正式模型](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o) · [動態與驗證紀錄](https://drive.google.com/drive/folders/1PvBP6_V6sf6BLJGQPDDhm_UyRJIXIHXg) · [舊版備份](https://drive.google.com/drive/folders/1HV7ORahDxm9PQTOFg8RLAhBcS-6IT8W_)

使用者指定採用 `20261213-yeh-drape`。完整 GLB SHA-256 為 `54db0cf8218908901e35eaf6162545df5e4b032d996d9a72fe2a9b9b0a678e53`，BLEND 為 `ab5e1d78ce4400b63251a190df9c0f256ec090976eda6676cef317baa66943bd`。兩者與相鄰的 `surfaces/` 328 檔一起取用。新入口以 `目前採用版本.json` 為準。舊版含 LOD1 移至專案備份區 [previous-20261211-yeh-stage-two](https://drive.google.com/drive/folders/1V7qG3DbKoWT0WUHxtS0k9SO_Mx1BCC1Z)。

本機原檢視器檢查 163 段、5,950 幀。掛載版複查部署、奔跑、向前跳與四格切換。後領斜視仍見局部背帶。共用規格檢查詳見 release-check.json。Head 網格映射及眼眉 Wink_L/R 目標缺漏，無完整換裝槽與遮罩對應。這版保留預算好的整裝表面，改臉、換裝後須重建對應範圍與動態。未發布新版 LOD1、FBX 或 Unity，未補登完整美術與遊戲驗收。

以下為採用前的歷史紀錄。


[全角色設定、Unity 試版與中間檔清理紀錄](../character-system.md)

## 整合試播副本

從[葉的 Blender 整合檔](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/yeh-motion-review.blend)開始。開檔先看蹲滾 F1–92，停止播放後在文字編輯器選內嵌 `Yeh_review.py`，每按一次 Alt+P 換段。第 12 次回到 F0，第 13 次回到蹲滾。無需另外套用舊腳本。詳見[重讀、試播與限制](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/README.md)。

此檔合併上肢、腕帶、袖子及蹲滾接力實驗。原生雙裝仍有袖臂交會、關節峰速與早段落地問題。先看[原裝](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/overlay-0.jpg)、[替換裝](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/overlay-1.jpg)的診斷，再看完整原速。開包右肘 F44、互動 F52.8 右臂、指令 F4.48 左臂須回查。採用版、GLB、FBX 和 Unity 交付未變。

## 前輪分檔試播

1. 開啟[上肢試播副本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/yeh-arm-review.blend)，在 Blender 文字編輯器載入 [advance.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/advance.py) 後按 Alt+P。逐次切換 11 段，第 12 次還原。若要一起測試[腕帶選配](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/README.md#腕帶選配試驗)，需在第一次切換前執行 [cuff_preview.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/cuff_preview.py)。詳見[原生雙裝、重讀與同鏡位對照](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/README.md)。先查指令右肩 F22.67、採集 F21、拋竿左腕 F12.52 及開包 F44。
2. 另開[蹲滾試播副本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-play/yeh-roll-play.blend)，載入 [toggle_relay.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-contact/toggle_relay.py) 比較左右腳接力，詳見[量測與還原方法](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-contact/README.md)。不得與較早的 clear 或 final 疊加。先看 F9–11 的提前離地及膝速，再看 F16 接出。
3. 兩個試播檔均未獲採用，未合併至同一版本。第一、二階段裁定、GLB、FBX 和 Unity 交付仍沿用前版。

## 前輪試播與阻擋項

[直接開啟原生蹲滾副本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-play/yeh-roll-play.blend) · [切換與重驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-play/README.md) · [本輪進度](progress.md)。從 F1 播至 F92，不做循環。保留 F16 事件，F20–32 接回待機。先看首次著地和頭部接出。另開[首次著地比較腳本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-entry/README.md)才能切換右腿外擴試版。

[原生蒙皮風險](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-balance/README.md)涉及整合試版 11 段。開包需分開核對原生突跳和[匯出後袖口](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-return/README.md)。其餘十段先看[逐窗實測](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-turn-native/README.md)。切勿直接關閉保體積或只按裸露像素延長袖子。採用版、GLB、Unity 交付物及原表裁定未更新。

## 第二階段右袖與落地試版

[整合模型與開包回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard/README.md) · [落地動作庫](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/landing-seam/LIBRARY.md) · [取消實測](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/cancel-runtime/README.md) · [Unity 資產](../unity-freshness.md)

先查開包 F44、F46–47 的袖口與肘部，再看蹲滾 F19 的踝速。原生落地和取消都用獨立動作庫，勿直接覆蓋通用待機。 本輪不更新正式採用或 BOTW-1 裁定。

## 歷史試版 · 包蓋拆面

[葉澄汐整合模型與回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/README.md) · [逐段變更](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/coverage.md) · [FBX 核對](../unity-freshness.md)

先看 D 段 F26 右肘穿袖，再重驗開包手勢、原生落地末段與提前取消。蒙皮後的袖子試修未寫入模型。 本輪未更動採用模型或既有裁定。

## 歷史試版 · 第二階段雙轉場

依[三角色共用驗收流程](../shared-review.md)核對[同版 BLEND、GLB、LOD1 與影片](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/README.md)。試版只改跑接跳與跑接停右腕，雙 GLB 兩裝 120 個取樣的右手套表面交叉由 76 降至 0。未驗完整包覆。原生[提前取消配對](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired-native/README.md)另存，直接取消仍有風險。未改正式模型及既有美術裁定。

[翻滾接站外底](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/toe-trial/README.md)須連同待機抬升，仍有左足擺動與上身差。[開包後段](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/bag-trial/return.md)局部雙裝改善，但需從 F6 前重排手套穿包，不能直接接回 F45。

[本機 FBX 包](../../../Art/_incoming/yw1/Assets/)依完整 GLB 輸出，含 163 段與主模型。[三角色同版核對](../unity-freshness.md)含時序與匯出範圍。

[七段雙精度權重複查](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/weight-review.md)保留內搭與襪子切換的目視項目。[開包獨立試算](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/bag-trial/open.md)覆蓋原生 F0–60，兩裝各 302 點。手部皮膚、手套對背帶和包體未檢出表面交叉。F21 附近的肘速、F46 附近的軸向扭轉及實際搜尋意圖仍需檢查。只驗記憶體中的原生 Action，未合併到上列三格式或 FBX。

## 跑接跳與開包重開

[基本八段三格式對照](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/eight.md)已核對原生、完整及 LOD1，另有[六段換版與接地](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/README.md)。檔內 F0 起。[跑接跳 YEH-HAND-006](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/hand-review.md)在 F5.5–7 右腕轉約 348°。[開包 YEH-BAG-056](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/bag.md)在 F55–58 右前臂與右手各轉逾 420°。第一階段共 4 待修、158 部分。開包第二階段仍暫緩。原速整裝美術尚未通過。

[潛移原生外底試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge/floor.md)兩裝最低 +0.207 mm，水平滑移與速度跳變未解。[七路核對](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge/native-phase.md)循環採 F0–40，F1 是實際接入相位。[F6 進場試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge/native-sway-in.md)改善速度但增加滑移，未併入外底試版。左滾褲腰[背景驗證紀錄](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/local-progress.log)另列。均未改採用檔。

## 潛移三格式實體試修

[BLEND、GLB、LOD1 與重開證據](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge/PASS-COPY.md)使用 rolls 來源，未合併左滾 whole 或轉場。三格式 F20–26 雙裝共 2,310 點靴間交會歸零，原生外底低於零平面、滑移與局部加速度仍待修。300 ms F6 接出改善，進場待修。右袖角度試修增加袖壁相交，退回。左滾腰部試驗未併入正式模型。

## 左滾整段試版與潛行、袖口複驗

[whole 雙裝場景與證據](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/WHOLE.md)已接回 F1–20。衣物、起步及形變仍待修。F8–20 雙裝 274 點的皮膚對褲管相交清除，早段 F3 仍相交，褲腰內外層另有折疊。潛移雙靴改試 pass-balanced，原生 300 ms 改試 native-sway-step，均不可替換原規格。右肘與袖口試修退回。保留正式來源。

## 左滾 F8–20 與髖部自交複驗

[本輪證據與重建順序](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/STRIDE.md)限定前輪左右腿分區的結論。髖中線並非 X＝0，F13 仍有局部皮膚自交。strideB 可作前段接回對照。兩版權重雖解局部自交，均新增褲管交會，已退回。潛行原片 F22.5625–24.0625 靴間交會另列待修，右袖試修仍未通過。

## 左滾整裝原生收勢、潛行與自用收手

[獨立測試場景與同版複驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/STANCE.md)以 stance 兩裝為 F13–20 續修基準。膝向修正後雙腿及左腿對衣物的交會在早段抽樣消失。仍需接回 F13 前、查褲腰接縫及原速換腳。潛行 300 ms 另案改善踝速，未改原 100 ms 規格。自用 700 ms 因右袖穿模延長而退回。未採用。

## 左滾幀間複驗、潛行換腳與收手

[本輪複驗與補丁](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/INTERVAL.md)揭露上一輪兩套各有一次新增褲腰交會。改試 paired 後，原 672 點及額外 1,080 點未再測到。仍需整裝與材質原速複驗。潛行雙 GLB 改試 load.json，原生只驗過 final.json，不能混用結論。物品使用建議完整播到 F40 再分層收手，仍缺遊戲端支援證據。均未採用。

## 左滾可編輯褲管、潛行與物品退出

[同版回讀與補丁](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/PANELS.md)記錄兩套褲管各 336 點，形態鍵回讀沒有左右互穿，也沒有新增褲腰交會。仍需查布邊縮短、幀間突跳與跨格式。潛行七條退出和進入使用 final.json。物品退出三格式事件吻合，原生外底仍受地面基準影響，缺實際道具互動。均未採用。

## 左滾支撐腳、褲管與物品退出試驗

[本輪重播、試算及背景進度](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/SUPPORT.md)仍以 rolls 為來源。優先核對褲腰漸變補償與既有面對，再處理 F12.25 雙腿接觸及落地前右踝峰速。物品自用與對他人使用接回待機已試修雙 GLB，尚未整合原生或驗證道具事件。採用與表格裁定不變。

## 左滾轉髖與 F13 接縫複驗

[左滾曲線、整裝對照及進場試算](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/PIVOT.md)以 rolls 為來源。原裝與替換裝 F16、16.5 抽查不再交叉，F13 已有腿部交會，晚段褲管及近地滑移未解。even 試驗可重建，沒有改採用版。下一輪優先將支撐調整延伸至 F10.5–13，再驗整裝與原速播放。

## 原生三向翻滾收勢 · 尚未合併

[收勢補丁與 100 ms 退出證據](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/FINISH.md)以 rolls 為來源。新收勢保留水平終點及片長，改以待機姿勢退出。三向雙鞋回讀未穿地，左滾 F16 整裝仍有雙腿及對側褲管交會。下一輪先修轉髖、落腳與 F13 速度接縫，補 100 ms 進場。原版與試版整裝背景檢查分開記錄。尚未同步 GLB 或完成美術驗收。

## 原生三向換步複驗

[換步、髮束及左袖紀錄](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/TRANSFER.md)沿用 rolls。400 ms 獨立換步經雙裝、三方向、進出共 12 條回讀，平滑曲線降低幀間膝加速度，仍有近地滑動。已驗補償後的端點位置，未替換 100 ms 混合。先試把換步移入預備與收勢，查速度接縫及整裝原速播放。外束 5 的兩對接觸屬既有接合，保留髮尾補丁。左袖 R3 不合併。

## BOTW-1 最新候選 · 四段翻滾與髮束接觸

從[試版與複驗紀錄](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/RESULTS.md)的 rolls 三檔接續，正式採用版維持原狀。雙 GLB 四段翻滾鞋底抽樣未穿地。原生三向翻滾左鞋首尾仍穿地，接待機下陷約 46 mm。分腳 IK 試驗改善鞋底，膝部峰值加速度卻上升約 36%，未合併。下一步驗支撐腳橫滑、膝速、髮束自交、袖口及正常速度播放。技術複驗未更動既有美術裁定。

## BOTW-1 前版 · 右手、蹲滾、髮束及掛杯

接續使用[三格式整合試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-joint/README.md)的 secondary-models，保留原先採用三檔。合併 121 段的 968 條髮束末節與其中 20 條掛杯軌，雙精度重讀及 Blender 曲線重開已核對，起訖對齊。其餘骨架與美術判定沿用下方限制。先回看五跳、chr_fish_wait 的循環與肩頸、背包接觸，再判能否換版。

[捲袖的壁間補丁](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sleeve-fix/README.md)修掉替換右袖 F19 新增三對交會，仍有貼臂及其他幀殘差。[十條換步試算](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-knee/README.md)改善膝速，骨盆支撐範圍未改善。[靴底留出樣本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sole/holdout.json)供查 100 ms 進出。這些局部修正獨立保留，未併至 secondary-models。

## BOTW-1 跑停、蹲滾聯合試版

[三格式聯合試版與同鏡截圖](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-joint/README.md)已從第二階段採用版派生。原生重開驗證 163 段，只改 Run to standing idle 和 chr_crouch_roll 的曲線，事件標記不變。兩個 GLB 各改 9 個鍵，重新量測與兩個獨立試修一致。前次兩處試修已合併到這個候選目錄，尚未換版。既有 Unity 壓縮包也未換版。

- [右手](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-hand-native/README.md)正常進出 164 窗維持原結果，提前取消直混尚有偏差。切入待機、跑步的配對資源與原始 Action 分開保存，不能據此宣告遊戲端已整合。
- [蹲滾](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-roll-native/README.md)已消除 F18 倒立。起身 F19 原生以靴身上圈接地，最低可見外底 −2.672 mm。GLB 外底 +1.500 mm。需改以最低可見外底查接地，避免在單一格式隨意整段上移。
- [107 條接回](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-step/README.md)的兩精度兩套共 41,516 個時間點組合已重測。QA_S001 需複查移重，QA_L065 右膝伸直附近有角速尖峰。骨盆水平投影僅為定位，不代替質心或平衡判定。
- [捲袖隔離試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sleeve-fix/README.md)在獨立 GLB。除接回等價，也要檢查內外壁、手臂與衣物接觸，通過前不併入三格式。

以上為定位證據。完整原速判讀、衣髮接觸與受影響的進出仍須逐段驗收。兩階段採用版評分維持原判。

## YEH-HAND-007 跑接停重開（前次紀錄）

共用[骨架旋轉篩查](../../../tools/acg-character/character_motion_screen.py)定位葉與洛恩 Run to standing idle 的右手局部 F7（0.233333 秒）。[四檔核對與試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-hand-stop/README.md)確認 F6–8 同向轉約 315°，首末直接差約 45°。以單鍵短弧替換後，手套相對腕速峰值下降約 76%。另有[蹲滾獨立試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-roll-fix/README.md)，兩者未合併、未採用。第一梯次美術 4 待修、158 部分。第二梯次 148 項擴充中 8 項原範圍通過、37 待修、103 部分，另 6 暫緩。跑接停為必要轉場，未重複計入擴充。

## 物理與系統複核

本輪先看[試版狀態](progress.md#botw-1-物理複核與試版)、[物理實測](secondary-motion.md)、[玩家實機](../gameplay-reference.md)、[捏臉](../face-system-audit.md)與[紙娃娃](../wardrobe-system-audit.md)。葉採用三檔未變。混搭交會先回看內外側，主髮與掛杯先查方向跳烘焙，捲袖先查跑步局部拉伸。試版不能回填採用版通過。

## BOTW-1 最新入口

下一批先讀[角色 SKILL](../../../.agents/skills/blender-anime-character/SKILL.md)、[擴充 SKILL](../../../.agents/skills/blender-game-motion-extended/SKILL.md)與[骨架美術複審及兩張新表](stage-one-art-review.md)。優先校準跑接停、四向跳和翻滾。第一階段 162 段美術中 4 待修、158 部分。第二階段計入蹲滾重開後，原技術範圍 8 通過、37 待修、103 部分、6 暫緩。下方較早表格留作技術追溯。

[107 組接合試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-integrate/README.md)已重匯兩款 GLB，比對 9 段原通過動作，並核對 BLEND 的原 163 段、形態鍵與驅動器。兩組衣物配對各 5,564 組姿勢未見三角面交會，原生結構外底仍低至 −3.950 mm。另查[回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-integrate-play/README.md)、[滑翔](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-glide/README.md)、[站姿](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-static/README.md)、[事件混合](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-events-mix/README.md)、[勝利轉場](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-victory-fix/README.md)。均未換版。

## 12 月 12 日新版技能續驗

先讀[新版技能續驗](progress.md#12-月-12-日新版技能續驗)。最新表為[第二梯次續驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次續驗.md)，由 qa/next-review.py 重建，舊表保留。工作區 qa/next-* 為本輪補驗與試版，採用檔未換版。潛行與對話的同一支撐滑移缺陷已達三輪停止條件。保留底稿與清理盤點。未驗收完畢前勿清理。

## 12 月 12 日並行複驗結算

優先讀[最新進度](progress.md)與[逐項裁定表](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次逐項裁定.md)。4 項在本機條件下通過，11 項待修，133 項部分，6 項暫緩。下一輪先重讀本機 [角色技能](../../../.agents/skills/blender-anime-character/SKILL.md)、[擴充動作技能](../../../.agents/skills/blender-game-motion-extended/SKILL.md)與[第二梯次逐項裁定](../../../.agents/skills/blender-anime-character/references/quality-gate.md#第二梯次逐項裁定)。以 11 項待修的失敗條件優先，既有試修未寫入採用模型。三輪無改善依缺陷分計，純量測不計。全項尚未完成，保留清理盤點。

本輪結果在本機 qa/close 及同層 close-*，未更新 Drive 快照。完整 GLB 與 LOD1 的 Blender 原生匯入及逐段影片已完成。重驗前核對三檔，工作卡若仍用先前評分表指紋，參見[舊表與重測方式](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close/README.md)。本機技能引用已更新。

## 12 月 12 日續驗

已用現行採用版完成[本機逐項複驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次逐項複驗.md)，見[進度](progress.md)。Drive 交接包保留先前快照，本輪新增資料在本機 qa。正式手冊仍只查到 UI，待有模型、掛點及頁面控制後重驗。六項維持暫緩。

先查 [47 項首尾差異](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-restore/首尾還原.md) 中的騎乘與攀爬。BLEND 對 GLB 的騎乘待機／跑動右前臂相差 17.74／11.35 mm，攀爬兩段左腳趾約 9.82 mm。核對試配鞍具及岩點實際接觸，保留原生鞋底厚度補正依據。再核對拾取、投珠、部署場地的遊戲地面與位移。此次只補量測，未試修，三輪無改善規則照舊。

本機 qa 內以 Python 執行 resume-contact/baseline.py 可比對兩梯次靴底，再以 resume-summary.py 生成逐項表。檢視器重測沿用 Chrome 專用設定檔，Node 執行 resume-film.cjs，依序傳入設定檔目錄、手冊開合定稿試配三格式採用.json、film.js 的路徑，再執行 resume-film/assemble.py。全項結束前保留清理盤點。

## 原接手資訊

已依要求恢復第二階段驗收。續作使用 blender-anime-character 與 blender-game-motion-extended。先讀[本輪進度](progress.md)及下列 QA 主表。舊版 18／100 是 12 月 3 日的評分紀錄。

## 接手位置

- 已採用版本為 `20261211-yeh-stage-two`。在專案根目錄執行下方指令，核對三檔後開啟[角色檢視器](http://localhost:8687/character-skill-demo.html?character=chr_protagonist_yeh_chengxi)。選取同名本機版本，完整及 LOD1 各應載入 163 段動畫。
- [Drive 角色根目錄](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o)有三個採用檔及「目前採用版本.json」。若需還原，將根目錄模型複製到下方 candidate，完整 GLB 檔名去掉 `_03b_blender`，其餘兩檔同名。從[第二梯次驗收資料](https://drive.google.com/drive/folders/1Z1d2XXRJvptwMnAOFm7lURZKGEmv0kcH)下載「第二階段驗收證據.zip」，保留結構解壓至 qa，另取同層清理清單。直接開啟「第二梯次_擴充動作驗收.md」，舊捷徑仍標 149 項。
- 首尾姿勢對照使用[第一梯次基準](https://drive.google.com/drive/folders/1mkojAghEevH9LG2cUzzl786cBQwsKZi5)的 candidate。這台電腦的專用量測腳本在 `Art/_incoming/20261211-yeh-full-motion/chr_protagonist_yeh_chengxi/qa/stage-two`，屬本機工作資料。110 個中間模型已清除，舊腳本若讀取試版需改用現行候選重新量測，避免直接重跑舊採用腳本。

```powershell
$role = 'Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi'
$receipt = Get-Content -Raw "$role/qa/手冊開合定稿試配三格式採用.json" -Encoding utf8 | ConvertFrom-Json
foreach ($file in $receipt.files.PSObject.Properties) {
    $hash = Get-FileHash -LiteralPath "$role/candidate/$($file.Name)" -ErrorAction Stop
    if ($hash.Hash -ne $file.Value.after) { throw $file.Name }
}
# 已有 8687 服務時直接開啟檢視器
./start_local.ps1 -Port 8687 -NoBrowser
```

## 續作順序

依驗收表查未完成的全動作首尾還原、穿戴與接觸、功能事件。先核對手冊正式遊戲道具是否已可取得，若仍缺則記為待驗，接著逐列補查其他缺證項目。逐項追蹤連續無改善輪數，三輪無改善即跳過並保留缺陷。撫摸宙獸五項及從包包取物一項維持暫緩。

整體項目完成後，依台北時間的最後修改日重掃「驗收完成後清理_截至1208盤點.json」列出的三個本機葉工作區，清除 2026-12-09 零時以前的檔案。盤點時有 7 檔，須以執行當時結果為準。

---

# 葉澄汐｜暫停交接（2026-12-03）

本輪在 `roll-transition-game-fit` 收尾。正式驗收通過 18／100（18%），82 項未收項。630 個適用評分格有 96 格達標、1 格低於門檻、533 格缺證。五個基本動作和五動作 GIF 已通過。跑步接待機、跑步接跳躍的混合支撐仍有缺陷。完整通過項目可由下列檢查列出。[逐項進度](progress.md) · [Google Drive 交接備份](https://drive.google.com/drive/folders/1nqouoFtQVoPexs9OEqd5iEi7WgOA-PI7)

## 接手與還原

1. 在 Drive 根目錄讀取 `revision.txt`，用全新專案 checkout 切到該 Git 版本。下載整個交接資料夾並保留目錄結構。Git 提供驗收工具、SKILL、展示台與展示用驗收表。Drive 的「最新模型」提供 BLEND、完整 GLB、LOD1 GLB 及核准的正面與多視圖，「驗收」提供兩份用途不同的卡及進度快照。
2. 安裝 Python 3.11 或更新版。從專案根目錄執行下列 PowerShell 指令，把第一行改成下載位置。還原工具逐份核對 SHA-256；預設還原接手所需資料。若要重現已清理的舊試修，可在全新 checkout 加上 `--include-history`。保留 `manifest.json` 及 `data` 全部分卷。
3. 以 QA 目錄內的現行工作卡與同層角色修正紀錄接棒。先跑收尾檢查，再查看分組覆蓋、缺陷和停止條件。

```powershell
$backup = 'G:\我的雲端硬碟\project\cosmos_chimera_forge backup\characters\chr_protagonist_yeh_chengxi\20261203_葉_18pct_暫停交接'
python "$backup/restore.py" .
$q = 'Art/_incoming/20261202-yeh-fit/chr_protagonist_yeh_chengxi/qa'
$card = "$q/roll-transition-game-fit/local-review.json"
python "$q/verify-round-close.py"
python tools/acg-character/quality_gate.py progress $card
```

## 下一個尚未收項的缺陷

`motion.transition / run-exit-support`。既有六幀混合證據顯示靴底低於地面約 33–39 mm。翻滾接待機已整合。接手後先讀現行卡與 `roll-transition-game-fit/transition-audit`。該目錄保留原支撐摘要、完整 GLB 的相位搜尋、兩個候選時點及原生 BLEND 測值。試驗選了跑步第 10 幀接待機、第 8 幀接跳躍，均混合六幀；仍缺兩個 GLB 在相同設定下的完整回讀與遊戲景別判讀。恢復修模前依 SKILL 執行 `pre-repair`，沿用已驗過的片段證據。服裝與髮型依分組逐件核對覆蓋，僅補缺證或明顯異常的部位。

最新三輪為 `roll-transition-game-fit`、`roll-transition-native`、`run-hair-loop-02`。Drive 清單的 `archive` 欄逐檔記錄已輪替的舊模型路徑與 SHA-256，可依需要還原。

## 收尾實測

已從備份在獨立目錄還原 6,330 個路徑，核對 5,880 份不同內容的 SHA-256。工作卡與展示用卡都重現 18／100 及相同的 630 格評分分布，修正紀錄可讀。37 個資料分卷均已核對 Google Drive 伺服器的 SHA-256。本機已清理 9 個早期輪次共 23 個模型檔（4,198,354,904 位元組），清理後現行卡仍通過相同的 18 項。
