---
name: blender-anime-character
description: Blender 日系遊戲角色製作與驗收。涵蓋獨立重建、外觀與換裝、蒙皮、骨架動作、持物與武器試裝、手腕解剖限制、碰撞與穿模修復及 BLEND／GLB／Unity 交付。
---

## 接手
造型只用核准正面圖、多視圖與設定，禁用主立繪及衍生檔。沿版以 `tools.project_drive.project_drive_root()` 查接手索引與目前採用版本.json，核對角色 ID、雜湊、依賴及備份。獨立重建或禁比舊版時隔離舊模型、截圖、量測及生成參數，新稿封存且獲准後才可唯讀比較。純驗收不改來源。

## 按任務選讀
先做一角一套或一個高風險片段，重開匯出檔確認再擴量。命令從專案根目錄執行。

| 任務 | 入口 |
|---|---|
| 外觀與展示 | 全角色預設[第 05 版混合光影](references/head-and-expressions.md#2-分離膚色光照與配件材質)，灰模與技術檢查除外。新角查[設定](../../../tools/acg-character/多角色生成.md)，再依[對圖順序](references/character-production.md)製作。重製查[問題定位](references/remake.md)，精修查[局部回歸](references/character-fit.md) |
| 素體、骨架與試裝 | 先查 Drive 的 `pipeline/blender-anime-character/reference-library/README.md` 對應人體、耳髮或軟組織章節。依[試裝流程](references/body-motion-fitting.md)及[服裝骨骼權重](references/body-and-wardrobe.md#服裝骨骼權重)處理 |
| 新編、重定向、補手指 | 先讀[動作來源與部位驗證](references/motion-source-coverage.md)，按來源選路，再走下列動態驗收 |
| 衣物、配件與次級動態 | 查[材料與接觸](references/motion-and-clearance.md#內側重疊與外側穿透)。工具另見[共用角色工具](../../../tools/acg-character/共用角色工具.md) |

## 動態驗收

持物動作必讀[真人操作與工具動力學](references/human-tool-motion.md)。先逐項查真人，再把手腕、前臂、五指、實物軌跡、重量、慣性和反作用力對照及缺證記入動作短表。
1. **雙手五指**　每段依[指骨與事件](references/motion-source-coverage.md#手指)核對肩肘、腕掌與各指骨鏈的聯動、受力與放鬆。缺軌及錯相都要查。
2. **人體禁止自穿**　含指間、指掌、雙手與遮蔽部位。實質穿越一律失敗，未測列待驗，不能套用衣物的視覺容許。
3. **腕關節**　全動作遵守人體結構。量雙腕相對前臂的屈伸、偏移與扭轉，過度旋轉、反折或蒙皮扭曲一律失敗。持物時連同實際負重與肘肩補償檢查。
4. **手持物對人體**　道具、武器、盾牌及其零件一律禁止穿入人體。唯一例外是實際握持期間，握持手五指在對應握柄接觸區的微量局部穿入。掌、腕、前臂、非握持指與人體自穿均無例外。必讀[實物與轉場檢查](references/motion-source-coverage.md#持物與轉場)並執行[動作短表](references/quality-gate.md#動作檢查欄位)。
5. **一般服裝與非手持配件**　優先核對材質、運動與碰撞回應。按[短表](references/quality-gate.md#完整循環與逐層檢查)判斷觀感，輕微交疊留證即停，嚴重影響視覺或動作才繼續修穿模。

先按[人體變形與接合](references/human-deformation.md)校準、修正並驗證主版與 LOD1。修正時先排除人體穿越，再凍結並重烘焙衣料。驗收用[成品回放](references/motion-preview.md#成品原速回放)。

## 交付
每角只交一組整合候選，依[共用短表](references/quality-gate.md)記錄結果、限制及未驗項。未授權不發布。
