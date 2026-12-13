# 主角葉澄汐專屬待辦

2026-12-13 · 目前採用 `20261213-yeh-drape`。以[交接紀錄](handoff.md)的完整雜湊對版。[正式模型](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o)與[驗證資料](https://drive.google.com/drive/folders/1PvBP6_V6sf6BLJGQPDDhm_UyRJIXIHXg)分開維護。所有修改另建候選。未獲下一次採用指示前維持現行版。

## 已證實和未證實的範圍

- 已採用整裝外觀及預先計算的表面。兩個模型、328 個附檔。原 HTML 本機檢查 163 段、5,950 幀，掛載 Drive 複查部署、奔跑、向前跳和四格切換。Blender 抽查四段及還原。
- 確認完整 GLB 的 rig 結構檢查無錯，face 有 5 項、wardrobe 有 6 項。沒有同版 LOD1。表情播放、全裝可見和預算碰撞都無法證明捏臉、混搭或即時物理可用。
- 技術篩查與正式美術驗收分列。早期時序與事件統計只當歷史對照。參照[共用流程](../shared-review.md)、[動作表](../../../.agents/skills/blender-anime-character/references/motion-art.md)及[重製檢查](../../../.agents/skills/blender-anime-character/references/remake.md)。

## 葉專屬待辦與完成條件

共用程式、名冊及跨角色測試由[全角色共用計劃](../shared-plan.md)追蹤。此處只記葉的模型、穿搭、動作與實測結果。

| 順序 | 工作 | 驗證與交付 |
|---|---|---|
| P0-1 | 鎖定輸入和對照 | 從採用索引核對兩個模型與 surfaces-release.json。空目錄重開、比較相機曝光及待機、跑停、翻滾、部署、開包、跳落。保存原始動作 ID、事件表、表情與接回基準 |
| P0-2 | 補臉部結構 | 正確映射頭部網格而不誤用 Head 骨。補左右眼與眉的 Wink_L、Wink_R 形態鍵。先以角色 profile 做單檔稽核，5 項清零。調顎寬兩端和歸零，檢查臉頰、眼皮、牙舌、耳頸、髮根，與視線及口型疊加 |
| P0-3 | 補紙娃娃結構 | 修 Body surface 的 shorts 遮罩對應及 shirt、ribbon、cup、hairpin、boots 五個必需槽。建立其餘裁片、髮件與配件的 owner、socket、遮罩、原裝、替換與卸下規則。6 項清零後查完整素體、純服裝、穿脫還原及非預設混搭 |
| P0-4 | 修後領與背帶 | 比對 try_back.jpg，拆開後領、白衣、背帶及提把。補後向取樣，驗待機、抬臂、開包、跑跳和倒地。查肩縫、內襯、前領壓領巾、髮束與包體。交最大深度、時間和修前後斜背影片 |
| P1-1 | 合併捏臉、換裝、動態 | 前三項結構和後領確認後，在同一模型套參數與穿搭。依共用 S2–S4 驗證葉的預設臉、微調臉與不同穿搭。確認更改不被整幀資料蓋回。原裝歸零比對 Release，混搭查接觸、回彈、循環和切換。明列預算組合及即時求解各自覆蓋 |
| P1-3 | 全動作與第二階段 | 以葉的 163 段動作逐 ID 核對基礎動作、時序、事件、表情與視線。原速多角度看重心、落地、手物接觸、過渡、互動和穿插。把遊戲互動與缺少的影片證據列待驗，按影響範圍回歸 |
| P2 | 葉的同版交付 | 依共用 S6 重建葉的 LOD1，查拓撲對應、切換、臉與穿搭一致。跑 profile check、trial 和同版重匯。依 Unity 工具輸出 Generic FBX、動作、表情及物理所需設定。標清匯出後丟失的能力。本機無 Unity，保留引擎實測待辦。各格式分開登錄，不沿用舊 Unity 套件結論 |

P0-2 至 P0-4 可分檔並行。由同一整合者在 P1-1 合併，先跑代表動作再擴大。每項記輸入指紋、輸出、失敗案例、證據和剩餘工作。以完整原速審閱與格式回歸決定放行，禁止由自動檢查直接推定美術通過。

## 保留與清理

- 保留本機 drape、reference、redesign 的候選及重建腳本、contact 的 rig-source.glb、cloth 的 motion.json 和 pack.bin、裁片資料、共用動作與驗收工具。reference 是 drape 的輸入，部分基底為硬連結，絕不可原地覆寫。舊過渡版被清理後不可再直接播放。
- 本機 20261211-yeh-stage-two/candidate 是共用工具原裝、替換裝與 LOD1 的測試來源。沿用它做工程測試時須重新標明版本，禁止冒充新 Release。歷史報告中已清掉的試算輸出只供追溯。
- Drive 前版整組移至 [專案備份區](https://drive.google.com/drive/folders/1V7qG3DbKoWT0WUHxtS0k9SO_Mx1BCC1Z)。現行採用只看角色根目錄的「目前採用版本.json」。留存清單與清理結果見同一 Release 驗證目錄。

## 清理複驗

清除 1,264 個舊衍生檔，作業前後本機可用空間增加 48,737,808,384 bytes。多個檔名指向同一硬連結，另有 NTFS 壓縮，不能用檔案長度相加作為釋放容量。前版位於 `cosmos_chimera_forge backup/characters/chr_protagonist_yeh_chengxi/previous-20261211-yeh-stage-two/`，搬移不釋放雲端空間。

`qa/cleanup_check.py` 驗證兩個主檔、163 段共 5,950 幀。清理後在 `qa/` 執行 `python -X utf8 smoke.py`，隔離重建第 0、6、9、21、118、38、12、111 段。八個 motion.bin 均與採用版 SHA-256 相同。全部重算尚未複驗。拓撲來源改為 contact/qa/rig-source.glb。保留原始 release-qa.zip 的歷史記錄，重建時以清理後的本機腳本與 cleanup-rebuild.zip 內同路徑檔案為準。補充包只包含腳本與紀錄，仍需本機保留的輸入及工具庫。
