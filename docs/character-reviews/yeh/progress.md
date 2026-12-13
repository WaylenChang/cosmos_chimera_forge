# 葉澄汐第二階段進度（2026-12-13）

## 2026-12-13 已採用整裝 Release

[葉專屬待辦](release-plan.md) · [全角色共用待辦](../shared-plan.md)

[交接與未結項](handoff.md)記錄 20261213-yeh-drape 的版本指紋、Drive 位置、舊版備份和共用系統限制。以下為採用前紀錄。

## 暫停待查看整合試播

[試播檔](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/yeh-motion-review.blend)與[切換說明](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/README.md)維持不變。本輪以下檢查未更新採用版或試播檔。

- [袖子距離保護](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-clear/README.md)每裝 203 組選面與 150 組新姿勢。跑步左臂仍有新增交會。
- [蹲滾初段](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-support/README.md)右外底穿地最深 4.48 mm，翻身持續支撐缺證。
- [雙 GLB 試驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-glb/README.md)比較保留原生修正版或原 GLB 軌跡兩種方式。
- [11 段人體 FBX 重匯](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-fbx/README.md)高密度取樣仍有位置誤差。23 條腕帶控制曲線未隨 FBX 往返，保留獨立鍵值。未驗 Unity。

## 雙層袖子與整合試播

[原生整合試播](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/README.md)重開確認原 163 段、130 個事件及新增 3 個 QA 動作。腕帶共新增 23 條控制曲線。每裝 128 個選面樣本和 75 個留出樣本，袖子自交面對累計降 29.85%／20.38%，頂點位移零。袖臂三角面交會累計仍增 0.15%／0.21%，不採用。留出樣本新增袖原面對臂三角面 155／186 對，另試兩層保護區減至 7／2 對，仍未達標。

[右腕三窗試配](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/wrist-fit/README.md)配合原十三窗，雙裝三窗的 120 次對照未增加腕帶交會，徑向增寬 12%，須查視覺比例與過渡速度。[蹲滾時間重排](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-tempo/README.md)降低多個峰速，卻延長前段離地，整合檔保留接力路徑。

## 11 段上肢修正及蹲滾接力

[上肢試播](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/README.md)維持原骨權重及保體積蒙皮，僅重分配 18 側手臂的軸向扭轉。52 窗兩裝各自峰值 166.155／184.140 → 0.483／0.489 mm。每 1/32 幀比對骨鏈共 24,530 組，末節方向最大差 0.01902°。[袖對臂交會減少但袖自交變多](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/shoulder-bridge/README.md)，[局部平滑](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/shoulder-smooth/README.md)也在留出點新增自交。[腕部](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/wrist-bridge/README.md)仍有腕帶與手套交會增加。[腕帶選配](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/wrist-combined/README.md)在 13／16 窗降低交會，另 3 窗維持角度版。11 段切換時片頭屬性均歸零，還原後腕帶頂點最大差 0 mm。高轉速及原速外觀待核。

[蹲滾左腳接力](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-contact/README.md)在雙裝各 1,090 點未見雙靴交會。F14–16 右外底近地累計滑移 10.19／9.93 mm。F9.613 之後兩腳近地時間重疊約 10.68 ms，先前無支撐空窗已改善。左膝峰速 11.26 m/s、F9–9.61 離地及整裝外觀仍待查。未驗真實受力。

## 原生突跳與接地試修

[原生跨界複驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-turn-native/README.md)確認開包之外另十段有突跳。[局部切換線性蒙皮](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-mix/README.md)雖降低中心點跳動，採集動作的替換袖仍出現面積萎縮與肩部穿插，未合併。[開包扭轉試驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-balance/README.md)及[右袖分區檢查](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-return/README.md)也未通過。舊版[左滾褲腰重試](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/../botw-version/anchor-retry/README.md)兩裝各 153 個已知時點無新增交會，但各五個保留時點仍有新增交會。

[蹲滾末段](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-speed/README.md)已製成[可切換試播副本](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-play/README.md)。F17.5–20 右外底近地累計滑移由 447.38 mm 降至兩裝 5.12／3.82 mm。[另加首次落腳切換](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/roll-entry/README.md)後，F14–16 從原裝 363.71 mm 降至 129.17／128.28 mm。原裝及替換各抽查 658 點，未見雙靴互撞，但 F11–14 右膝峰速由 7.17 增至 8.21 m/s，尚未採用。

## 第二階段右袖與落地試版

[整合模型與開包回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard/README.md) · [落地動作庫](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/landing-seam/LIBRARY.md) · [取消實測](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/cancel-runtime/README.md) · [Unity 資產](../unity-freshness.md)

原生開包右袖修正已重開，接回待機、跑步歸零。雙 GLB 兩裝 F24–43.5 原視角的半幀露肘取樣歸零，收包晚段及內部交會仍待修。 本輪不更新正式採用或 BOTW-1 裁定。

## 歷史試版 · 包蓋拆面

[葉澄汐整合模型與回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/README.md) · [逐段變更](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/coverage.md) · [FBX 核對](../unity-freshness.md)

兩精度兩裝開包的手部交會由 74／3,844 降至 0。右袖、動作速度與原生落地接續仍待修。 本輪未更動採用模型或既有裁定。

## 歷史試版 · 第二階段雙轉場

依[三角色共用驗收流程](../shared-review.md)核對[同版 BLEND、GLB、LOD1 與影片](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/README.md)。試版只改跑接跳與跑接停右腕，雙 GLB 兩裝 120 個取樣的右手套表面交叉由 76 降至 0。未驗完整包覆。原生[提前取消配對](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired-native/README.md)另存，直接取消仍有風險。未改正式模型及既有美術裁定。

[翻滾接站外底](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/toe-trial/README.md)須連同待機抬升，仍有左足擺動與上身差。[開包後段](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/bag-trial/return.md)局部雙裝改善，但需從 F6 前重排手套穿包，不能直接接回 F45。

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

## 左滾轉髖與 F13 接縫複驗

[左滾曲線、整裝對照及進場試算](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-version/PIVOT.md)以 rolls 為來源。原裝與替換裝 F16、16.5 抽查不再交叉，F13 已有腿部交會，晚段褲管及近地滑移未解。even 試驗可重建，沒有改採用版。下一輪優先將支撐調整延伸至 F10.5–13，再驗整裝與原速播放。

## YEH-HAND-007 跑接停重開

共用[骨架旋轉篩查](../../../tools/acg-character/character_motion_screen.py)定位葉與洛恩 Run to standing idle 的右手局部 F7（0.233333 秒）。[四檔核對與試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-hand-stop/README.md)確認 F6–8 同向轉約 315°，首末直接差約 45°。以單鍵短弧替換後，手套相對腕速峰值下降約 76%。另有[蹲滾獨立試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-roll-fix/README.md)，兩者未合併、未採用。第一梯次美術 4 待修、158 部分。第二梯次 148 項擴充中 8 項原範圍通過、37 待修、103 部分，另 6 暫緩。跑接停為必要轉場，未重複計入擴充。

## YEH-ROLL-018 蹲滾重開

[人體動力學複核](../skeleton-dynamics.md)確認第一階段及第二階段的 chr_crouch_roll 在 F17–19 頭高急劇折返。第二階段完整款頭高 988 → 500 → 1,219 mm，同時髖高 787 → 807 → 845 mm。[採用版回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close/replays/chr_crouch_roll.mp4)與[抽幀](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-skeleton/crouch-roll-15-20.jpg)可見 F16.7 已進入起身、F18.2 又倒轉、F19.5 再站起。舊判已留存，這段依重大缺陷重開，暫停沿用為合格來源。原 9 項模型條件通過中含本段。重開後第二階段有效技術狀態為 8 通過、37 待修、103 部分、6 暫緩，均仍須滿足第一階段美術。重驗需覆蓋原生曲線、匯出、全身原速、接地、穿戴、F16 事件與低姿接回。

## BOTW-1 物理複核與試版

先讀[服裝、髮型及配件實測](secondary-motion.md)。[原生接合](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-integrate-native/README.md) 107 組已讀回，另抽 30 個完整場景姿勢。另有[兩步接合](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-step/README.md)，把 100 ms 延至 400 ms 並按支撐狀態交換 10 組先後腳。雙 GLB 各兩套各 10,379 點，換腳後未見雙腳同高於 3 mm。近地滑移指標中位 143.958 → 0.508 mm，仍需查重心、事件延後及時長可用性。初版[重匯狀態](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-step/status.txt)不代表換腳後重匯。

[攀爬](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-climb/README.md)雙 GLB 試配 64,464 個姿勢無交會。[騎乘](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-ride/README.md)握套搭手臂校正後兩精度各 0/312 交會，但拇指間隙仍達 1.10 mm。[倒地起身](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-recovery/README.md)等倒地 F30 持 4 幀再接，原生橋段外底仍低至 −2.757 mm。以上均是試版，正式採用與技術統計維持原判。

## BOTW-1 最新入口

下一批先讀[角色 SKILL](../../../.agents/skills/blender-anime-character/SKILL.md)、[擴充 SKILL](../../../.agents/skills/blender-game-motion-extended/SKILL.md)與[骨架美術複審及兩張新表](stage-one-art-review.md)。優先校準跑接停、四向跳和翻滾。第一階段 162 段美術中 4 待修、158 部分。第二階段計入蹲滾重開後，原技術範圍 8 通過、37 待修、103 部分、6 暫緩。下方較早表格留作技術追溯。

[107 組接合試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-integrate/README.md)已重匯兩款 GLB，比對 9 段原通過動作，並核對 BLEND 的原 163 段、形態鍵與驅動器。兩組衣物配對各 5,564 組姿勢未見三角面交會，原生結構外底仍低至 −3.950 mm。另查[回放](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-integrate-play/README.md)、[滑翔](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-glide/README.md)、[站姿](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-static/README.md)、[事件混合](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-events-mix/README.md)、[勝利轉場](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-victory-fix/README.md)。均未換版。

## 12 月 12 日新版技能續驗

本機採用版仍是 `20261211-yeh-stage-two`。三檔 SHA-256 符合採用收據，Drive 的「目前採用版本.json」版本相同。依 `d2e47bf` 分項補驗，[本輪逐項續驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次續驗.md)取代[原逐項裁定](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次逐項裁定.md)，首尾、事件判斷保留。148 段中 9 段在所列模型條件通過、36 段待修、103 段部分。六段暫緩。試驗檔、外部位移與假設的切換路徑均未採用。

- [髮結飄帶](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-hair/README.md)擴至 148 段。雙 GLB 兩套穿搭逐半幀共 40,672 組，對頭部與帽子三角面零交會。原生快取和完整場景仍分列。
- [23 段靴底與事件](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-floor/README.md)有 12 段低於模型零面。拾取 F10 的事件點靴底為 −78.595 mm，垂直補正試算 +78.688 mm 會移動手部。投珠和部署場地最低點分別在 F5.25、F39.75，事件幀不需抬高。需以正式物件和地面驗交接。
- [45 條雙匯出轉場](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-links/README.md)測試 100 ms 混合，222 組相位中 167 組曾低於零。含來源或目標已低於零的案例。另取兩端非負、中途下陷的 17 條做[位移曲線試算](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-links/curves.md)。固定振幅的最低點仍達 −0.454 mm，最高達 +33.842 mm。依相位個別補正後，獨立時間點最低 +1.102 mm。仍須查水平支撐、端點速度與道具交接。
- [原生五輪試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-nla/README.md)確認倒地 F30 或戰敗 F45 經起身再回待機可改善下陷。五段路徑在 −4 mm 試配地面上最小餘量 +0.214 mm，模型零面仍低至 −3.786 mm。潛行與對話支撐滑移連續三輪未達改善門檻，保留缺陷並停止同一修法。
- [攀爬試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-climb/README.md)雙 GLB 全 60 個整幀相位、兩種時長、雙方向與雙穿搭共 8,640 組姿勢零交會。原生試版四相位重開共 544 組亦零交會。原採用版仍可重現。
- [騎乘試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-ride/README.md)雙段三格式雙穿搭 996 組半幀姿勢未見指定表面交會。拇指與四指分居握把兩側，末節最近頂點間隙 0.564–1.285 mm，褲腰離散垂距 6.46–13.42 mm。坐實與切換另驗。
- [原生生活動作驗證](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-life/README.md)以來源和目標各自單播作對照。21 條路徑 102 組起始相位，靴身對零面正負與雙 GLB 一致。17 條路徑的 82 組確認混合新增下陷。烹飪、鍛造、採集、設陷阱、復甦隊友、自用與對人用道具、拋竿、收竿共九段在這些條件下由部分改列待修。
- [生活動作原生試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-life-fix/README.md)將相位補正實作成 NLA 疊加軌。82 組相位共 2,952 個獨立驗證點，靴身最低 +0.360 mm。17 路各自重開重建，高度相同。結構外底仍低至 −3.950 mm，水平滑移仍達 5.415 mm。
- [攀爬完整場景](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-climb/scene-check.json)已重開。原四個時點可重現交會，啟用修正軌後為零。
- [滑翔抓點與補償](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-glide/README.md)在兩段動畫同步後仍有風擺相差。抓點旋轉和原點旋轉的位移不可混用。[背景檢查](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-glide/status.txt)以兩種翼面狀態檢查 660 幀。首個監測器因紀錄被鎖定而退出，已由 monitor.py 接手同一 Blender 程序，完成以 verified.txt 與報告為準。
- [步行與蹲行](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-walk/README.md)十條轉場 38 組相位，36 組在三格式均下陷。兩段改列待修。腳步標記和地面支撐分判。
- [騎乘坐墊與混合](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat/README.md)改用雙墊和雙臂修正，996 組單段與 312 組混合未見坐墊穿入，手部交會由 200/312 降至零。原生替換套裝第 23 幀仍有 4.629 mm 急降。
- [兩梯次外觀資料](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-material/README.md)完整與 LOD1 各自對照。材質、嵌入圖片、網格定義和每種精度 479 條形態鍵權重曲線一致。仍須分開判斷首尾骨架姿勢和衣髮動態。
- [游泳待機與移動](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-swim/README.md)三格式雙穿搭共 3,684 個水位樣本。水面待機在 +1.000 m 水面及一秒線性變至 +1.750 m 深水的測試條件通過。移動仍列部分，F5–23 開始下潛會再露唇，原首尾改姿也待確認。
- [站姿進出](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-stance/README.md)109 段各測一次進出。218 條路徑中 25 條中段新增下陷，13 段改列指定模型條件下待修。11 條靴身未低於零，182 條另核。[基準比對](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-stance/baseline.md)內 75 段原生靴身單播在約 −20.4 mm，雙 GLB 各自與第一梯次逐半幀最低高度相同。角色馬達與場景地面另驗。
- [首尾改姿來源](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-material/relative.md)47 段逐端分離父骨帶動與局部變更。蹲行的首末各有 118 個世界座標變動，反解後局部僅髖部移動 16.35 mm。
- [騎乘平滑試版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat-smooth/README.md)原生替換套裝 22.5→23 幀左墊降幅從 4.629 減至 0.664 mm。先前兩份中間 JSON 經獨立重算確認內容相同。平滑後需再驗混合。
- [四段翻滾](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-roll/README.md)依特例在 F20 播畢、保留 3.515 m 根位移及 100 ms 接回待機條件通過。已核驗四支影片指紋和 F16 解鎖標記。三方向靴身下探最多 41.86 mm，短滑留觀察。直接混回原點會倒拉。
- [四向跳躍及蹲跳](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-jumps/README.md)五段維持部分。原首尾改姿依據待補。100 ms 接回待機，F27–30 可行。80 ms 跑入四向跳，目標 F1 時從跑步 F21 起切可行，雙 GLB 從 F0 播則改為跑步 F7。蹲跳從 F0 播，受測 37 個起點皆曾低於模型零面。
- [原生逐半幀量測](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-support-fixed/README.md)共 10,168 組，靴身與結構外底各有 96、138 段曾低於世界零面，含非地面動作。舊單幀序列有 10 段受翻滾自訂屬性殘留影響。[修正工具後的對照](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-support-fixed/recheck.md)顯示原順序、反向與十段子集各指定幀的左右靴差為 0，兩輪相同排序全半幀差亦為 0。舊原生單幀數據由新表取代。
- [勝利進場](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-victory/support.mp4)按 [控制器](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-victory/runtime.json) 的 AnyState 60 ms 進場，潛行移動 F7 起切三格式靴身均下陷逾 46 mm。原生正反序與雙穿搭均重現，改列此條件下待修。遊戲角色仍為其他 FBX。
- [站姿中段試修](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-stance-fix/README.md)25 條按格式重算 13 點曲線，原生與兩匯出靴身均高於零面。原生外底仍低至 −3.815 mm，水平滑移未解。直接使用原生位移，匯出只達 3/25。
- [75 段支撐面](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-platform/README.md)中 68 段可在分格式參考面保持近地，同面套站姿會懸空。[7 段保留 480 mm 根位移接回](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-moving/README.md)末幀接回有效，提前三幀有懸空。右足支撐、滑移與兩個事件前半幀負值尚未收項。
- [修正後騎乘試配](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat-regression/README.md)平滑後重驗 936 組。舊預覽誤將第一塊坐墊行程疊入第二塊。只用[奔跑修正版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat-regression/ride-fixed.blend)及[切換修正版](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat-regression/switch-fixed.blend)。[完整場景重開抽驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-seat-regression/checks.json)奔跑 12/12、切換 11/11 均無交會。正式載體與遊戲承重尚未驗。
- [滑翔進出](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-glide-join/README.md)三格式各 32 窗。沿用純滑翔抓點補償會造成混合中錯位，進場結束前 8.33 ms 仍差 88–107 mm。需依實際混合手位及抓放時機另驗。
- [事件播放時鐘](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-events/README.md)三格式各於 30 fps 接收 121 筆模型事件。從第一鍵播放須扣起幀，GLB 經 Blender 匯入後需另讀原事件表。24 fps 整幀輪詢有 97 筆延遲。實機接收、遊戲目標與效果另驗。
- 遊戲倉庫遠端 HEAD 仍為 [9fd059e2](https://github.com/changweilin/cosmos_chimera/tree/9fd059e2193ae748ee7c083e56215d79f7080325)。Drive 的 world_props 依手冊、book、handbook 檔名未找到正式道具。[遊戲端核查](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-runtime/README.md)仍適用，同版實機與正式手冊未驗。

## 12 月 12 日並行複驗結算

採用版 `20261211-yeh-stage-two` 未改。148 項已登記裁定，**模型條件下通過 4 項、待修 11 項、部分 133 項**。五段撫摸與背包取物仍暫緩。遊戲實機另列，整梯尚未通過。[逐項裁定與 148 段影片](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次逐項裁定.md) · [量測方法及限制](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close/README.md) · [三格式首尾](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-restore/首尾還原.md) · [遊戲綁定](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-runtime/README.md)

通過飛行懸停、前飛、潛水懸停及潛水前進。雙 GLB 的兩套穿搭與 Blender 原生 NLA 以 100 ms 測雙向四相位，潛水測試水面為 +1.750 m。[原生轉場](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-air/NLA.md)與[預設套裝髮結重播](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-air/hair.md)記下範圍。兩梯次同幀飄帶頂點差最大約 0.003 mm，冷啟動首末形變差為既有現象。

| 待修項目 | 實測限制與下一步 |
|---|---|
| [騎乘待機、奔跑](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-ride/README.md) | 分格式試配消除交會仍未包握。保留試配數值，正式鞍具到位後重驗。 |
| [攀爬懸掛、移動](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-climb/README.md) | 任意切換會穿入岩點，固定端幀的 400 組樣本均無交會。需確定實際切換是否受限。 |
| [潛行待機、移動及對話待機、手勢](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-nla/README.md) | 原生 NLA 直接混合有反向旋轉與缺通道。暫存動作修正恢復端點，外底和水平位移仍待處理。另見[雙匯出切換](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/close-land/README.md)。 |
| [倒地、起身](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/復甦觸發八十毫秒轉場.json)及[戰敗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/戰敗修正後待機銜接.json) | 提前復甦與戰敗直回站立會下陷。重驗中斷時點和允許的接回路徑。 |

兩種精度各重匯 163 段，排除暫緩後各逐幀讀回 157 段、5,506 幀。148 項擴充動作均重播兩種精度與兩套穿搭，手套對上衣的 40,672 組半幀樣本未見交會。96 項的 121 個規定事件三格式相符，另 52 項不適用。所查遊戲主分支仍用暫用 FBX，22 項同名、3 項替代、123 項未綁，未執行 Unity。正式手冊仍缺。以上統計取代下方較早的局部進度，舊證據保留。

## 12 月 12 日續驗

本機採用版 `20261211-yeh-stage-two` 三檔已核對，模型未改。148 項擴充動作中，101 項首尾與第一梯次的差異在 0.01 mm、0.01° 篩查值內，另 47 項需對照既有修正。96 項的 121 個事件在三格式均相符，52 項未列事件。遊戲觸發及正式手冊道具尚待驗證。其餘 6 項維持暫緩，整梯未結案。

檢視器從本機清單載入完整版，另以同版本路徑載入 LOD1，兩者各 163 段且雜湊符合。排除暫緩項後，各 157 段以同一動畫混合器逐段停止再啟動，按約 30 Hz 推進至末端，對照獨立建立的場景直接取首末，節點世界矩陣與形變權重最大差為零。此測試未混合轉場，也未判定衣髮外觀。

兩種 GLB 與雙穿搭自第 1 幀逐半幀取樣，排除水面待機後，低於模型零平面的動作由 123 項降為 92 項，這 92 項曲線均與第一梯次相同。拾取第 10 幀 −78.596 mm，投珠第 5.5 幀 −34.854 mm，部署場地第 39.5 幀 −29.585 mm。三段已在檢視器加格線各播兩圈，影片按最近實播樣本重排，畫面標示實際取樣幀，未掛道具。遊戲地形與位移補償待測，不能由零平面直接裁定穿地。12 段雙精度雙穿搭手套與上衣共 3,816 組姿勢未測到交會。

本機證據（需保留 Art 工作目錄） [逐項複驗](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/第二梯次逐項複驗.md) · [首尾還原](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-restore/首尾還原.md) · [接觸](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-contact/README.md) · [功能事件](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-events/README.md) · [檢視器讀回](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-play.json) · [雙穿搭影片](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-film/replay.mp4) · [最低點附近畫面](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/resume-film/peaks.jpg)

## 續驗前紀錄

[交接與還原](handoff.md) · [驗收主表及證據包](https://drive.google.com/drive/folders/1Z1d2XXRJvptwMnAOFm7lURZKGEmv0kcH)

154 項中暫緩 6 項。其餘 148 項已核對 Blender、完整 GLB 和 LOD1 的時序，121 個規定事件均符合。逐項首尾、外觀、穿戴與互動仍有待驗內容，完整通過數尚未結算。

最後採用的 `chr_handbook_open` 已在試配手冊完成開合、翻頁與收手。原生模型取樣 473 個姿勢，開合時食指與封面間距最大 0.31 mm，第 23～30 幀共 57 次取樣皆接觸活動頁。兩種 GLB 各測 237 個姿勢，手套與書本零交會。雙穿搭各 473 個姿勢的手套與上衣檢查亦為零交會。其餘 162 段動畫沿用前版。正式遊戲手冊綁定待驗。

三個採用檔已核對本機及 Drive 伺服器 SHA-256。第二階段清除 110 個過渡模型，合計 43,085,446,424 bytes。下方舊評分卡與同目錄 JSON 僅記錄當時進度。

---

# 葉澄汐本機驗收進度

本輪已收尾。下一個對話可從[交接說明](handoff.md)取得 Drive 備份、還原步驟及待驗轉場。

2026-12-03，現行候選 `roll-transition-game-fit`。本機驗收卡 SHA-256 為 `07c34254b79babfd44cb81570f36d969b70f679240f37857cddde8c86a25f762`。

正式通過 **18／100**，本輪新增五動作 GIF 交付驗收。82 個副項尚未收項。630 個適用評分格中，96 格達標、1 格低於門檻、533 格待補證。

翻滾改為遊戲全身景別、正常速度看一個完整循環。起滾、滾轉與起身清楚，短暫局部偏差可接受；只有正常播放可見的明顯問題才回看局部。翻滾動作一致性門檻為 8／10，翻滾片段已通過，跨片段混合另列驗收。角色共用紀錄共 12 個部位、22 筆逐部位修正紀錄。

### 基本動作與轉場

五個基本動作均已驗收。每個片段均以三格式重開或重匯核對；跑、跳、蹲起另逐幀比較膝角速度、靴底支撐與循環接縫。翻滾末接待機時，原生 NLA 曾在混合第 35 幀再次倒置。獨立 Blender 轉場場景已校正髖部四元數符號、保留水平根位移並固定左腳；重開後六幀混合左踝水平漂移 0 mm，最低靴底約 0.50 mm。原生主檔已內建可選動作 Roll to standing idle。45 幀骨架軌跡與已驗場景一致，六幀交接左踝水平漂移 0 mm。完整與 LOD 已沿用各自原有的待機骨盆高度，兩檔首尾 45 幀重匯讀回。交接開始靴底為原翻滾姿勢的 −4.26 mm，第 38 幀站穩後約 +0.50 mm，左踝水平漂移低於 0.002 mm。展示台可點「翻滾接待機」。本組轉場已整合。另已檢查六組基本動作交接；三格式的奔跑接待機、奔跑接跳躍在六幀混合期間靴底低於地面約 33–39 mm，已登錄待修。

### 分組覆蓋

27 件服裝與配件、26 件髮件已分入 15 組。既有對照、展示及動作圖覆蓋了 9 件的景別辨識格，其餘維度仍逐件核對。另以現行 BLEND 的四向裝回／隔離圖定位第一條細髮。它位於馬尾下緣。六條髮片的組名改為「馬尾外層與側髮片」，第一條已獨立核對景別辨識與空間一致性。背包與兩件吊飾各自一組。執行 `progress` 可查看全部 53 件的共用維度與個別補驗原因。

五條馬尾外層髮片在完整 GLB 與 LOD 的奔跑循環接縫均有跳位，約 39–68 mm。五條已完成試修、三格式重開與本機整合。奔跑首尾差均低於 0.001 mm，中段維持原動作。第五條第二輪採球面插值，接縫區單幀峰值降至 12.26 mm；其他四項動作待判讀。

整體髮流已驗收。正側設定、底髮與整髮五向、後斜換光及三格式五動作的證據已綁卡。五向物件識別圖已逐件記錄空間層次。以角色高 180 像素檢視奔跑，第四條側髮的可見首尾位移最高 1.97 px，主束 4.32 px；相鄰幀相應為 2.12 px 與 3.73 px。三視角全身畫面可辨兩者仍在髮型輪廓內，保留觀察，其餘動作續驗。

### 修正次數與修模前決策

| 部位 | 累計修正 | 缺陷 ID | 同缺陷連續無改善 | 最近結果或下一步 |
| --- | ---: | --- | ---: | --- |
| 身體關節 | 1 | abdomen-flex-seam | 0 | 髖骨與脊椎間的權重改為平滑過渡。三格式深屈第 20、24 幀可見的前腹橫線已消失。 |
| 站姿待機 | 1 | idle-left-sole-height | 0 | 整合後三格式待機左靴高度約 0.50 mm，支撐穩定。 |
| 背包 | 3 | pack-side-pocket-volume | 0 | 第一輪外擴造成碰撞。第二輪保留吊杯活動空間，兩款三格式共 1,242 個取樣幀均無吊杯與袋身交面。 |
| 背包 | 同上 | roll-left-strap-outer | 0 | 肩帶修正已整合，沿用原有接觸證據。 |
| 吊杯 | 1 | cup-sleeve-outer | 0 | 微調位置後，兩套造型、三種格式共 1,242 幀均維持掛接，未發現非掛點交會。現行卡已結束此缺陷，重修檢查要求先確認新缺陷及證據。 |
| 右捲袖 | 1 | sleeve-skin-roll | 0 | 改善，保留歷史。 |
| 短褲腰部 | 8 | waist-outer-crossing | 0 | 改善，保留歷史。 |

部位累計只計已登錄結果的實際修正。修模前檢查與登記計畫均不增加次數。同一缺陷連續第 4 次無顯著改善即保留分數並換項，其他缺陷的改善不會清除此紀錄。

可在保有本機證據的工作區執行下列命令，從現行卡與角色共用輪次紀錄重建報表。

```sh
python tools/acg-character/quality_gate.py progress Art/_incoming/20261202-yeh-fit/chr_protagonist_yeh_chengxi/qa/roll-transition-game-fit/local-review.json
```
