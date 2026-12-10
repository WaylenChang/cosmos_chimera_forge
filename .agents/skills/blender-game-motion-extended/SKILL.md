---
name: blender-game-motion-extended
description: 在 Blender 製作或驗收基本五項以外的角色遊戲動作。適用於指定慢走、攻擊、格擋、倒地、施法、職業互動、其他擴充片段或全動作覆蓋。
---

# 擴充遊戲動作

1. 依[角色兩梯次工作表](../blender-anime-character/references/quality-gate.md#兩梯次工作表)讀取 Drive 的角色動作規格與角色設定，把每個適用的擴充片段 ID 同時列入兩張表；依武器、持握模式與方向保留獨立條目，缺片段標為待交付。第一張只驗正常速度下身體動作自然、協調及循環或單次銜接連貫；第二張驗裝備、衣髮與道具穿模、目標接觸及功能事件。兩個範圍獨立裁定。
2. 依[逐段參考與角色表演](../blender-anime-character/references/motion-and-clearance.md#遊戲動作的逐段參考與角色表演)編排指定片段。區分攻擊與進攻號令，核對預備、出手、事件幀及收勢；格擋檢查防守側與裝備間隙，倒地檢查接觸順序，職業互動依角色設定核對手勢與道具。指定動捕時沿用[重定向流程](../blender-anime-character/references/mocap-retarget.md)。
3. 重複操作沿用[跨角色共用工具](../../../tools/acg-character/共用角色工具.md)。需要網頁驗收時，使用同一[角色展示頁](../blender-anime-character/references/motion-preview.md#互動式-2d3d-展示)，從片段選單選擇 GLB 內的實際動作。
4. 第一梯次用正常速度全身播放判讀骨架。第二梯次在現行候選與實際匯出檔重播指定片段，依[穿模與動作切換](../blender-anime-character/references/motion-and-clearance.md#服裝問題幀與動作切換)記錄問題幀。全動作委託另依[逐幀驗收](../blender-anime-character/references/motion-and-clearance.md#全動作逐幀修形與驗收)核對每個交付格式。交付預覽依[指定片段 GIF](../blender-anime-character/references/motion-preview.md)，附實際片段 ID、候選版本與未結項目。
