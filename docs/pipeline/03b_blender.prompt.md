<!-- COSMI-PIPELINE/2:blender -->
# Blender Image-to-3D／Prompt-to-3D
{{model_input}}
參數：`{{parameters_path}}`；輸出：`{{output_path}}/`
直接以 Blender 製作完整模型，不以粗糙幾何堆疊充當成品。
1. 判定原型（人形、怪物、生物、奇幻生物或超自然物件），搜尋並查閱相關外形、解剖、材質、骨架與運動資料；無法搜尋則註明。
2. 依本次輸入全新設計並建模，不套用或抄襲舊 3D 檔；依生物或機械構造與對應 `prompts/skeleton_actions.md`（角色 151 動作含 10 類武器共用動作組／劍盾格擋同步攻擊／立體移動 6 支與蹲下 4 支、7 槽裝備掛點、`sw_*` 彈簧骨與 `Idle_Art`／宙獸 69 動作含 `climb`、蹲下 4 支、21 類 `body_plan`、`Socket_EggCore`、`Socket_Weapon_R`/`L` 空掛點且不繪製武器與虛擬大手；蹲下攻擊／道具／投擲／捕獲須經 120ms `StandUp` 先站立再播站立 clip）配置蒙皮、關節與動作。
3. 由 Blender 直接儲存 `models/{{asset_id}}.blend`、匯出 `models/{{asset_id}}.glb`，保留拓撲、UV、材質與骨架。
4. 每次修改後檢查正、背、左、右、上、下視角及動作關鍵幀：臉／感知器官不被遮擋，軀幹與肢體完整連接；無破面、孔洞、透視露空、錯誤法線／貼圖、部件互穿、離體或關節錯位及各部位獨立亂移。
5. 重開 `.blend` 並重新匯入 `.glb` 驗證；交付 `models/`、`rig/`、`animations/`、`previews/`、`manifest.json`，記錄未完成項；不交 ZIP。
{{bestiary}}
