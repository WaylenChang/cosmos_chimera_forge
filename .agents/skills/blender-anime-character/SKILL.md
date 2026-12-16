---
name: blender-anime-character
description: Blender 日系遊戲角色 2.5D 渲染、獨立重建、外觀精修、捏臉、整件換裝、動作驗收及 BLEND／GLB／Unity 交付。
---

## 接手與選路
只用核准正面圖、多視圖與設定，禁用主立繪及其衍生檔。
- 獨立重建或禁比舊版時，跳過舊模型目錄、截圖、量測與生成參數。新稿封存且獲准後才可唯讀比較。
- 沿版精修用 tools.project_drive.project_drive_root() 查全角色接手索引與目前採用版本.json，核對 ID、雜湊、依賴與備份。

## 先做一組能驗證的樣本
**全角色預設採用第 05 版「混合＋臉部冷暖光」**（2026-12-16）。新角、既有角色、換裝、靜態與動作展示均按[渲染與驗收標準](references/head-and-expressions.md#2-分離膚色光照與配件材質)處理。臉部沿用《原神》式分色並加入少量冷暖光，其餘部位採《奧術》式厚塗。灰模、無光照與技術檢查保留原用途。

外觀必按[對圖順序](references/character-production.md)做一角一套。先鎖全身與眼神，再多角度捏臉、整件試穿。重開匯出檔看過才擴量。
新角查[設定](../../../tools/acg-character/多角色生成.md)。人體、骨架、耳髮與軟組織先查 Drive 的 pipeline/blender-anime-character/reference-library/README.md 對應章節。按需查[工具](../../../tools/acg-character/共用角色工具.md)。

## 驗收、發布與交接
每角只交一組整合候選。軟材依[材料與接觸](references/motion-and-clearance.md#內側重疊與外側穿透)試動。穿模按整體視覺裁定，允許不影響觀感的交疊。必跑[短表](references/quality-gate.md)，回報可見差異與未驗項。純驗收不改來源，未授權不發布。
