---
name: blender-game-motion-extended
description: Blender 擴充遊戲動作、互動與轉場。用於指定技能、攀爬、游泳、五指握持、武器與盾牌碰撞、手腕旋轉、取消及全片段回歸驗證。
---

依[角色共用流程](../blender-anime-character/SKILL.md)的[動態驗收](../blender-anime-character/SKILL.md#動態驗收)執行，切換、取消與回復同樣驗五指聯動、人體自穿與物品物理。短表選 `motion`。先讀[持物與轉場](../blender-anime-character/references/motion-source-coverage.md#持物與轉場)。腕部過轉或扭曲、人體自穿、手持道具／武器／盾牌穿入人體都要退修。只容許握持中五指與該握柄接觸區微穿。按[動作檢查欄位](../blender-anime-character/references/quality-gate.md#動作檢查欄位)填證並執行 review，缺證不可通過。

1. 用遊戲片段 ID 列出委託範圍、意圖、前置狀態、接觸或命中事件、可取消區間及接回狀態。改時長時同步重標事件。
2. 並排易混片段，從實際前置動作進入，分別測正常播畢、中途取消及重複觸發。核對移動方向、支撐、握持、道具掛點與回復，確認前段姿勢或衣料權重未殘留。差異與缺證寫回同一短表。
3. 既有移動先按足底接觸重分類。走路核對交替支撐、雙支撐與重心轉移，正常跑步核對騰空、單腳落地緩衝、擺臂和前傾。依角色比例與真人參考比步頻、步幅、速度、滑步及起停，禁止只靠調速區分走跑。

持物動作必讀[真人操作與工具動力學](../blender-anime-character/references/human-tool-motion.md)。先逐項查真人，再把手腕、前臂、五指、實物軌跡、重量、慣性和反作用力對照及缺證記入動作短表。
