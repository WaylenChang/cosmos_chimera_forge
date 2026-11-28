## 2026-11-28 · catalog@2.18.0 · 新增 8 類武器（共用既有動作組）與 4 種特殊盾

- `catalog.js`（v2.17.0 → v2.18.0）：`WEAPON_ANIM_GROUPS` 併入 Q-A40 新武器，不增 clip：`scythe` → `sword_2h`；`flail`、`sickle_chain` → `axe_1h`；`boomerang_chakram`、`sling`、`blowgun` → `dagger_wand_1h`；`war_banner` → `spear_2h`；`harpoon_gun` → `bow_shield_offhand`。仍為 10 組、142 支角色動作、16 個 Animator 參數。
- `Data/schemas/craft-item.schema.json`：`weapon_type` 加入 8 類新武器；新增 `equipment.shield_type`（`spiked` 棘盾／`mirror` 鏡盾／`pavise` 立盾／`grimoire` 魔導書，Q-A41），只允許 `kind: shield`。
- `Data/{character-anims/character-anims,creature-grip-anims/creature-grip-anims}.json`：同步 cosmos_chimera 的武器組與持握模式武器清單。
- `ACTIONS.character` 擴充至 **151** 支（Q-A42 新增 9 支非常規武器專屬 clip，帶 `weaponType`／JSON `weapon_type`：`atk_scythe_reap`、`atk_sickle_chain_throw`、`sup_war_banner_plant`、`atk_boomerang_throw`、`atk_boomerang_catch`、`atk_sling_whirl`、`wpn_blowgun_idle`、`atk_blowgun_shot`、`atk_harpoon_reel`）；`SKELETON_SPECS.character.animator_parameters` 擴充至 **17** 個（新增 `WeaponType`）；`tasks.js` `character-model-rig` 5.4.0 → 5.5.0；同步 `Data/schemas/character-anim.schema.json`（clip `weapon_type`）。
- `docs/pipeline/{characters,creatures,moves}/skeleton_actions.md`：武器組表、持握模式參考、副手盾清單與武器專屬 clip 更新。`Drive/` 與遠端 Google Drive 鏡像尚未同步。

## 2026-11-28 · catalog@2.17.0 · template@(character-model-rig@5.4.0) · 拳套／拳劍、10 類武器共用動作組與劍盾格擋同步攻擊

- `catalog.js`（v2.16.0 → v2.17.0）：新增 10 類 `WEAPON_ANIM_GROUPS`（空手與 `fist_katar` 拳套／拳劍共用 `unarmed_fist`）、`SKELETON_SPECS.character.animator_parameters` 擴充至 **16** 個（新增 `WeaponAnimGroup`、`BlockAttack`）、`ACTIONS.character` 擴充至 **142** 支（新增 51 支各武器共用動作組待機／格擋／攻擊與劍盾格擋中同步攻擊 `atk_sword_shield_guard_*`）。
- `Data/schemas/{craft-item,character-anim}.schema.json` 與 `Data/{character-anims/character-anims,creature-grip-anims/creature-grip-anims}.json`：加入 `fist_katar`、`weapon_anim_groups`（與 clip `weapon_anim_group`）及 `pose_rules.guard_rule` 劍盾格擋反擊傷害減半說明。
- `tasks.js`、`docs/pipeline/`、`docs/drive/`、本機 `Drive/` 及遠端 Google Drive 唯讀鏡像同步更新至 `v2.17.0` / `character-model-rig@5.4.0`（共 142 支角色動作、16 個 Animator 參數）。

## 2026-11-27 · catalog@2.16.0 · template@(character-model-rig@5.3.0, creature-model-rig@5.3.0) · 對齊最新 cosmos_chimera 角色與宙獸動作／骨架格式

- `catalog.js`（v2.15.0 → v2.16.0）：新增 21 類封閉 `BODY_PLANS`、`SKELETON_SPECS`（character/creature runtime 合約），角色動作擴充至 **91** 支（新增 `dive_idle`、`dive_move`、`fly_idle`、`fly_move`、`climb_idle`、`climb_move` 6 支立體移動），宙獸動作擴充至 **69** 支（新增 `climb` 攀爬移動 1 支）。
- `anatomy-profiles.js`、`pipeline.js`、`forge.js`：支援 21 類 `body_plan` 對應解剖與骨架策略（匯出 `COSMI_ANATOMY.bodyPlans`）、`visualFields` 納入 `body_plan`、`getClipCategory()` 辨識 `climb`。
- `Data/schemas/{character-anim,creature-grip-anim}.schema.json` 與 `Data/{character-anims/character-anims,creature-grip-anims/creature-grip-anims}.json`：補齊角色 `bind_pose` (`t_pose`)、`showcase_clip` (`Idle_Art`)、`rig_conventions`（`unity_humanoid`／`mpfb_game_engine`）、`sw_*`/`_end` 彈簧骨前綴與 14 個 `CharacterAnimatorDriver` 參數（含 `StandUp`）；補齊宙獸 `rig_type`、`max_bones` (`120`)、`egg_alignment_socket` (`Socket_EggCore`)、`body_plans`（21 類）、`pose_rules.hatch_rule`、`climb` 及 `hatch_emerge`（210f）clip 定義。
- `tasks.js`、`docs/pipeline/`、`docs/drive/` 與 `Drive/` 鏡像：更新 `character-model-rig@5.3.0` 與 `creature-model-rig@5.3.0`（修正角色 7 槽正式名稱 `main_hand`/`off_hand`/`head`/`upper`/`hands`/`lower`/`accessory`、`acg_prop`/`acg_hidden` 屬性、ADR-0015 NPC UMA 撤回說明與各流程模板／骨架規格文件）。

## 2026-11-26 · catalog@2.14.0 · template@(passive-vfx@1.0.0) · 新增被動技效果動畫 Prompt 模板

- `catalog.js` 新增 `PASSIVE_VFX`（6 種發揮影響力觸發時刻 `impact_moments`、4 種輕量提示樣式 `cue_styles`、3 階星級提示強度 `intensities`）。
- `tasks.js` 新增 `passive-vfx@1.0.0`（前綴 `pfx`）：明確規範被動效果僅於實際發揮影響力時觸發（攻擊強化於攻擊時、防禦強化於受擊時、異常類於成功造成對手異常狀態時）、純視覺提示不影響戰鬥系統（`visual_only: true`、`affects_combat_rules: false`、`hit_stop_ms: 0`）、不連續重疊出現（`non_overlapping: true`、`retrigger_policy: "ignore_while_active"`、`min_interval_ms: 1500`、`max_concurrent_per_unit: 1`）。
- 串接 `task-flow.js`、`pipeline.js`、`wiki.js`、`drive-storage.js`、`forge.js`、`index.html` 與 `tools/validate_art.py`。

## 2026-11-26 · catalog@2.13.0 · 宙獸破蛋動作 hatch_emerge

- `catalog.js` `ACTIONS.creature` 新增 `hatch_emerge`（210 幀＝30 fps 7 秒，涵蓋 cosmos_chimera `docs/design/creature-eggs.md` 破蛋節拍 ③ 破口～⑤ 初啼；`ev_spawn_fx@0` 破口、`@60` 脫殼、`ev_end_lock@200`）。每個物種一支，起始為蜷縮 pose，蜷縮中心對齊蛋殼 `Socket_EggCore`；各形體（`body_plan`）的破蛋方式見 `creature-eggs-catalog.md`。

## 2026-11-25 · tool@2.12.0 · 四型態鎖定同步操作

- 四型態審查預設勾選「鎖定同步操作」，同步旋轉、依體型換算的縮放／平移、統一正側背與 45° 視角、相同動畫、播放／暫停、進度與參考圖；取消勾選可獨立操作。無相符動畫時明示，不播放其他動作替代。
- 同步審查標籤只更新目前可審查交付版本的草稿；共同意見需另行確認套用，仍須確認送出才會逐筆寫入 Drive。保留獨立版本選擇、已完成保護及模式記憶。
- 修正前置缺件已被下游成果取代時的交付版本顯示，新增相機對齊、動畫匹配及同步標籤回歸測試。

## 2026-11-25 · tool@2.11.1 · 四型態同步並列互動 3D

- 預設四型態總覽改為 2×2 獨立 GLB 互動視窗，每窗可旋轉、縮放、重設視角、選擇並播放／暫停實際動畫；窄螢幕自動改成單欄。沿用內附 model-viewer，共用渲染器。
- 精確讀取指定交付版本、驗證 GLB 與描述檔 SHA256；缺模型或錯誤明示，不以其他型態／程序骨架替代。切換版本或離開審查時釋放暫時 Blob URL。
- 保留管線進度追蹤、獨立參考圖、單型態完整骨架／拓撲／時間軸驗收；記憶使用者明確選擇的審查模式。更新新舊模式回歸測試。

## 2026-11-25 · tool@2.11.0 · 宙獸四型態審查（預設）

- 成果審查台依同一演化線並列幼年、少年、成年、超載四型態，顯示交付版本、預覽、缺件與獨立狀態；保留單型態與互動 3D／動畫驗收。明確單型態設計維持原流程。
- 可分別選擇四型態的審查結果與意見後一次送出；僅處理有明確選擇的 Drive 交付包，逐筆沿用原審查規則，遇錯停止並回報完成筆數。未識別型態不參與批次。

## 2026-11-23 · catalog@2.11.0 · tool@2.10.0 · 整合 AGC 宙獸形態標籤與混搭路由至鍛造台

- 宙獸設計去重與表格強化：更換 11 條與已生成宙獸或彼此撞型之未生成草稿線原型並修正 `line_metal_citadelbull` 4 足翼牛構造，於 `Data/schemas/creature.schema.json`、`gen_designed.py`、`designed.js`、`forge.js`（已設計項目規格／審查預覽）與 `game-data.js`（宙獸列表／詳細卡）納入多標籤 `design_prototypes` 與 `base_entity`／`morphology_primary`／`morphology_secondary`，並新增全圖鑑對照表 `docs/design/creature-roster-table.md`；同步更新所有 27 條未生成宙獸 `creature-concept` 生圖 Prompt。
- `catalog.js` 新增 `CREATURE.base_entities`（4 類基礎存在軸）與 `CREATURE.morphology_tags`（8 大形態標籤，對應 `.agents/skills/agc-morph-*`），並新增 `getWeightedMorphologyPrimary`、`getWeightedMorphologySecondary` 與 `resolveMorphologyGuide` 軟性權重與混搭解析工具（全去識別化，含 `bio-totem` 自動觸發 `sensitivity: review`）。
- `forge.js` `FIELDS.creature` 新增可鎖定／重抽的 `base_entity`、`morphology_primary`（60–70% 主標籤）與 `morphology_secondary`（0–2 個副標籤，30–40%），支援空陣列重抽與概念摘要／審查卡預覽。
- `pipeline.js`（`appearance()`）與 `tasks.js`（`creature-concept@6.6.0`）自動輸出形態標籤與混搭指引至外觀設定與生圖 Prompt。

## 2026-11-17 · catalog@2.9.0 · data@1.2.0 · 同步現行遊戲資料並新增道具／裝備／場景物件任務模板

- 從 `cosmos_chimera` 同步 `Data/schemas/`（含 `craft-*.schema.json`、`egg.schema.json`、`env-materials.schema.json`、`food.schema.json`、`ingredient.schema.json`）、`Data/balance.json` 與最新批次（`life-crafting-draft-01`、`p3-12-env-materials-draft-01`、`p3-31-ecology-draft-01`、`p4-05-eggs-draft-01`、`p5-03-creatures-draft-03`、`d0-s1-six-stats`），並重產 `designed.js`（35 條宙獸線、3 位角色）。
- `catalog.js` 新增 `CRAFT_OBJECTS`（D0-U2／D0-U3：單雙手武器、盾牌、上下身防具、飾品、採集工具、陷阱、製作器皿、料理食材與三階材質）與 `WORLD_OBJECTS`（P3-11～P3-29：聚落建築與橋樑、城牆工廠隧道、奇觀地標、植被作物、地質礦脈晶洞、小物件與載具及六種星球生態）。
- `tasks.js` 新增 `craft-item-design`（製作／裝備／道具設計）與 `world-object-design`（場景／世界物件設計）兩個任務模板，`forge.js` 補上對應 `subjectId` 命名規則。

## 2026-11-17 · catalog@2.8.0 · 依 cosmos_chimera 遊戲架構擴充角色與宙獸 GLB 動作清單

- 依 `cosmos_chimera` 現行設計（直接操作主控宙獸、格擋／彈反／破防／失衡／BOSS 狂暴、招式突進 `dash` 與遠程目標點爆破 `burst@target`、騎乘／游泳／潛水／飛行滑翔、生活採集／採礦／釣魚／營火料理與復甦／製作鍛造／陷阱／手冊與超載指令）擴充 `catalog.js` `ACTIONS`。
- `character` 動作由 33 支擴充至 50 支；`creature` 動作由 26 支擴充至 45 支，既有 clip ID 全數保留相容。
- `forge.js` 3D 動作檢驗新增「生活採集」分類篩選與對應分類規則。

## 2026-11-13 — 任務流程圖視覺精簡（無框三軌）

- 以細線與互動節點呈現共用起迄，立繪分成 Colab + AI + Blender 與 AI + Blender 上下平行後端，文字直接建模另成第三軌。
- 移除分支外框、擇一建模外框、Image-to-3D／Prompt-to-3D 路線標題；保留可選節點、手機跳轉、水平捲動及懸停說明。

## 2026-11-13 — Tool 2.9.1：Drive 延後載入與 Pages 快取修正

- 同步 metadata／預覽時容許 GLB 延後下載，資產抵達後即可開啟指定驗收連結。
- Pages 建置依程式與樣式的實際內容雜湊產生版本 URL，避免部署後仍混用舊的 Drive 載入程式。
- 修正 Linux CI 虛擬環境 launcher 測試檔缺少執行權限的問題，保留 production 執行權限檢查。

## 2026-11-13 — Tool 2.9.0：Drive 互動 3D 驗收

- Prompt Forge 加入互動模型驗收視窗、資產選擇、實際動畫切換、暫停／時間軸、正面重設與驗收連結；GitHub Pages 以原 Google 登入讀取 Drive 的 GLB、四視角和影片，不使用 Colab runtime。
- `review_viewer.json` 指定包內最終模型、SHA256、相機方向與預覽資源。模型、貼圖與影片留在私人 Drive；Pages 僅部署程式與 Google model-viewer 4.1.0 元件，不變更資產共享權限。
- 修正巢狀動畫 manifest 蓋過根 manifest、原始 source／rig 搶先於含動畫 models/ 的選擇、GLB typed-array 邊界，以及切換資產後沿用上一模型動作的問題。

## 2026-11-13 — Anime3D 執行修復與葉澄汐管線查核

- 新增獨立 SkinTokens mesh-to-rig CLI 階段、真正 joints／weights 結構檢查及 source／rig 分開雜湊續跑；綁骨失敗不接受舊模型。葉澄汐已完成 Colab L4 真實 Pixal3D／SkinTokens 推論；任意其他骨架仍需各自驗證。
- 修正 Colab 儲存格反斜線換行、明確來源圖片／已完成立繪路徑、subject_id 綁定與非人形 Tripo 路由；新增葉澄汐 spec 及不呼叫付費 API 的 preflight。
- 成功 source GLB 依 SHA256 續跑，付費 POST 結果不明時禁止自動重送；外部程序失敗不接受舊 QA 報告。
- 開源後端不再假設有 Tripo preset；檢查真正蒙皮與所有必要動畫往返，保留已有動作，排除 Blender 5.2 骨架顯示物件造成的材質誤判。
- 葉澄汐依實際 52 骨骼映射完成三段程序動作與動畫重載，交付 GLB／Blend、貼圖四視角、影片及互動驗收檢視器；目前待人工品質核准。

## 2026-11-12 — Tool 2.8.0：依類型建立 Anime3D 管線

- 依角色／宙獸原型及實際解剖拓撲，分流人形、動物、怪物、翼類、多足、蛇形、植物、無機物、機械及機甲；同時支援混合型與人工覆寫。
- 新增 Colab 通用執行器與獨立後端 adapter 介面、來源內容雜湊、分階段續跑、嚴格區分 dry-run 與付費 Tripo 授權。
- Blender 增加不同拓撲的暫定 Rig／程序化動作／機械零件與樞紐、GLB 往返檢查、多角度 QA 圖及待審品質報告；不足以完成視覺驗收時不自動通過。
- 網頁 3D Prompt 帶入解剖與骨架策略；加入 Python／Node CI 分流與錯誤回退測試。
- 外部 AniGen／Pixal3D／PartCrafter／Prompt-to-3D 模型仍需實際安裝的可執行 adapter，未完成實機端到端驗證，不能當成已完全自動化的可用模型。

## 2026-11-12 — Tool 2.7.0：Drive 快取與設定頁
- 新增帳戶隔離的 IndexedDB 資產快取（24 MiB／包、80 MiB／帳戶、TTL 可設定）；登入後快取優先顯示並重新驗證雲端 metadata。
- 新增響應式設定頁：版本資訊與部署版本檢查、Google 登出、清理快取、強制同步、快取開關與期限、自動同步、立繪 Prompt 模式。
- 清除快取不影響雲端資料；主動登出或憑證失效清除本地私人快取。版本號採 SemVer minor 更新。
- 新增快取與設定頁測試，將新腳本及 version.json 納入正式部署。

# Changelog

- 2026-11-12 · tool@2.6.0 · 精簡操作介面為圖示按鈕與懸浮提示、收合管線說明；恢復主頁及已設計項目檢視捲動；角色與宙獸預覽改用 Drive 審查包 metadata 及彈性圖檔名稱匹配，缺圖時顯示明確提示。

格式：`日期 · 元件@版本 · 變更`。版本規則見 README.md。

- 2026-11-12 · tool@2.6.0 · 角色／宙獸改用 Drive 深層目錄與六個獨立步驟 Markdown prompt，外觀與格式參數分開；審查支援原位核准、退件備份及立繪／3D 成對移入完成區，移動失敗嘗試回復；主流程逐檔匯入／匯出。

- 2026-11-11 · template@(creature-model-rig@5.0.1, character-model-rig@5.0.1) · Image-to-3D 提示詞增加原型判斷與資料搜尋，將研究結果用於原創外觀、骨架及動作設計。

- 2026-11-11 · template@(creature-model-rig@5.0.0, character-model-rig@5.0.0) · Image-to-3D 提示詞要求依立繪全新建模，使用 Blender 直接交付可編輯 .blend 與匯出 .glb，並於交付前檢查臉部遮擋、破圖、穿透及軀幹與身體連接。

- 2026-11-11 · tool@2.5.0 · 將立繪／3D 目錄與既有 Prompt 搬至 Google Drive `project/cosmos_chimera_forge/`（`argon_blender` 保留原位）；所有任務模板修訂版新增統一相對路徑規範。網頁加入 Google OAuth 與 Drive ACL 檢查、雲端成果包載入及 Prompt 讀寫；Pages 改為明確清單建置，排除私人資產，移除本機絕對路徑與內嵌真實成果測試資料。

- 2026-11-10 · data@1.1.0 · tool@2.4.1 · 角色與宙獸數據格式對齊 cosmos_chimera，雙向同步與共同維護：
  - **角色數據格式標準化 (`character.schema.json`)**：新增與 `catalog.js`、`tasks.js` 及交付包 `concept.json` 完全一致之 `Data/schemas/character.schema.json`，涵蓋身分身形、族裔性別、年齡數值（整數 cm）、個性故事與收服道具。
  - **宙獸數據與六階領域性情同步**：同步 `Data/balance.json`（6 階開戰半徑 0m~28m 與玩家平衡數值）、`creatures.json`（進化等級門檻、草稿性情調整）與 `relation.schema.json`。
  - **資料驗證工具與測試移植**：引入 `tools/validate-data` 與 `tools/tests/test_validate_data.py`，支援本專案對 `Data/` 獨立執行嚴格 JSON Schema 與 cross-reference 驗收。
  - **重產 `designed.js`**：更新御三家日、月、星三線型態之領域性情標籤，確保立繪與 3D 任務組裝規格一致。

- 2026-11-10 · tool@2.4.0 · Prompt Forge 新增「我的最愛 Prompt 清單」與「已設計項目清單」同頁區塊及審查雙向跳轉：
  - **我的最愛 Prompt 清單功能**：在鍛造台 Prompt 輸出區新增「⭐ 收藏此 Prompt」功能，可將當前 Prompt 文本、任務模式、主體 ID、型態階級、種子與完整參數快照加入本地收藏（支援持久化於 localStorage）。提供即時過濾搜尋、一鍵「📋 複製 Prompt」、「⚡ 載入至鍛造」完整還原設定，以及「🗑️ 移除收藏」。
  - **已設計項目清單獨立區塊**：將 `designed.js` 的定案宙獸（日、月、星三線御三家）建立為同頁之專屬清單區塊，完整呈現四階進化型態（幼年、少年、成年、超載）、數值規格、外觀設定與招式。支援整線與個別型態一鍵鍛造立繪／3D Prompt，並可將任意型態一鍵加入「我的最愛」。
  - **審查欄位檢測與智慧跳轉**：我的最愛清單與已設計清單皆具備「審查欄位」，即時比對成果審查台收錄之立繪與 3D 成果包狀態（✅ 已核准、🟨 待審查、❌ 退回）。若有對應審查包，提供「🔍 跳轉審查台」一鍵切換視圖並鎖定目標任務包與型態；若尚未載入則提供快捷搜尋導航。

- 2026-11-10 · tool@2.3.0 · catalog@2.5.0 · template@(creature-model-rig@4.4.0, character-model-rig@4.4.0) · img-to-3D Prompt 與成果審查台全面納入「長時間靜止週期動作」：
  - **Prompt 規格擴充（`idle_long`）**：在角色與宙獸 3D 管線之動作清單中新增 `idle_long`（長時間靜止週期動作，120 幀 / 4 秒，loop）。明確規範 3D 生成 AI 需實作自然深呼吸微動、眼神/耳尾極低頻微顫與微幅重心微調，首尾幀完全閉合銜接無跳幀，確保定力靜止時具備真實生命感且無根骨骼漂移。
  - **交付清單對齊**：`manifest.json` 與檔案結構範例預設納入 `cr_<stage>_idle_long.fbx` 與 `chr_idle_long.fbx`。
  - **成果審查台驗收與 3D 檢視**：
    - 右欄「動作檢驗」與總覽規格新增「靜止週期審查」準則，列入待機與長週期靜止雙驗收標準。
    - 3D 檢視器動作中文化與關鍵字搜尋支援 `idle_long`；程序化模擬預覽支援 4 週期平滑呼吸微動曲線。
    - 舊版任務包一鍵升級引擎自動補入 `idle_long` 動作槽。

- 2026-11-10 · tool@2.2.0 · 成果審查台新增「🧊 3D 動作檢驗」與互動檢驗功能：
  - **3D 舞台即時動畫播放器（Three.js WebGL）**：成果審查台新增專屬「🧊 3D 動作檢驗」檢視模式，支援直接載入並即時渲染 3D 模型（GLB / FBX）。提供 OrbitControls 視角軌道旋轉/平移/縮放、多角度視角預設（正/側/背/透/置中）。
  - **全套骨骼動作即時切換與時間軸檢驗**：完整支援 32 組角色與宙獸動作切換、播放/暫停、循環/單次播放、可拖曳的精確時間軸拖曳桿（幀數與秒數即時對照），以及 0.25x ~ 1.5x 多檔播放速率。
  - **動作事件標記（Event Pins）與骨骼拓撲可視化**：在時間軸上自動標記 `anim_spec.json` 定義的事件幀（如 `ev_footstep`、`ev_hit` 等）；支援一鍵開關「🦴 骨骼架構」與「🕸️ 網格拓撲布線」，便於檢查骨骼權重與減面品質。
  - **右欄「動作檢驗」分頁面板**：新增專屬「動作檢驗」分頁，依「基礎移動」、「戰鬥受擊」、「指令召喚」、「招式攻擊」、「輔助場地」、「道具背包」、「互動撫摸」進行即時分類與關鍵字搜尋。每個動作均標註幀率、秒數、循環性與事件，並支援獨立勾選驗收通過進度條與審查報告匯出。
  - **離線單頁零依賴**：本地內建 Three.js、OrbitControls 與 GLTFLoader 於 `vendor/`，離線單頁與線上 GitHub Pages 皆能即開即用。

- 2026-11-09 · tool@2.1.0 · 確立「本專案解壓審查、核可後交付至 cosmos_chimera」雙階段工作流：
  - **審查工具與資料包全數遷移至本專案**：完整遷移 `validate_art.py`、`validate-art`、單元測試 `test_validate_art.py` 與 `fixtures/art`、歷史資料包 `Art/_backup_v1/` 及所有未審查 ZIP 與工作目錄至本專案。主遊戲專案 `cosmos_chimera` 徹底淨空，僅保留審查通過後入庫之資產與遊戲本體代碼。
  - **一鍵解壓解壓在本專案（`Art/_incoming/<task_id>/`）**：點選「⚡ 一鍵解壓至本專案」或在終端機執行 `powershell unpack_incoming.ps1`，成果完整實體解壓至本專案審查目錄，解壓後的圖檔、3D 模型與 manifest.json 即刻供成果審查台完整檢閱、3D 預覽與審查註記。
  - **審查核可後交付至 cosmos_chimera**：審查覆核確認通過後，透過「🚀 交付至 cosmos_chimera」按鈕或 `powershell unpack_incoming.ps1 -DeployToGame`，將成果推送到主遊戲專案（`cosmos_chimera/Art/_incoming/<task_id>/`）接續執行 Unity 入庫驗收管線（`validate_art.py`）。
  - **名冊欄快速解壓**：名冊欄「⚡ 一鍵解壓 Zip」解壓目標同步預設為本專案審查區，維持純粹且乾淨的審查沙盒邊界。

- 2026-11-09 · template@(creature-model-rig@4.3.0, character-model-rig@4.3.0) · img-to-3D Prompt 全面去冗餘精簡：
  - **立繪包既有資料不再重複**：徹底拔除來源立繪壓縮包內已有的概念設定（名稱、屬性、外觀基底、性別、身高、道具等文本描述）與型態標註，不向 3D AI 重複灌輸無關幾何重建之企劃資訊。
  - **精簡 3D 規格專注工程數值**：直接給定拓撲面數預算與貼圖解析度規格，去除過渡冗贅。
  - **修正交付區塊與清除冗餘**：修正 character-model-rig 交付 manifest 格式重複打印問題，清理 manifest 中不必要的 missing 佔位範例，保留精確直觀的檔案樹與 manifest.json。

- 2026-11-09 · tool@2.0.1 · template@(creature-model-rig@4.2.0, character-model-rig@4.2.0) · 3D 管線指定與批量模式切換整合至「Prompt 輸出」列，移除中欄多餘選項區塊：
  - **模式切換移至「Prompt 輸出」分段列**：在右側 Prompt 輸出區頂部提供 `[🎯 指定處理模式]` 與 `[📦 批量處理模式]` 快捷按鈕，直接切換產出對應版本。
  - **精簡任務選項區塊**：從中欄任務選項中移除 scope 欄位與說明橫幅，保持選項區乾淨。
  - **相鄰備份目錄歸檔**：無論哪種模式，立繪包處理完畢後均嚴格移動至相鄰之 `image_backup/` 目錄。
  - **極致精簡原則**：去除所有與 3D 拓撲、貼圖、骨架及動作無關的贅詞冗述。

- 2026-11-09 · tool@2.0.0 · template@(creature-model-rig@4.1.0, character-model-rig@4.1.0) · 分開宙獸與角色的 img-to-3D 管線項目並全面去冗餘重構：
  - **3D 管線解耦為獨立任務項目**：將原本共用之混合管線 `model-rig` 正式拆分為「宙獸 Image-to-3D 建模、綁骨與動作 (`creature-model-rig`)」與「角色 Image-to-3D 建模、綁骨與動作 (`character-model-rig`)」。
  - **嚴格對齊 2D 立繪開發包**：輸入圖精準對齊 2D 開發包之正面基準圖（`_front.png` 1:1）與正交三視圖合圖（`_turnaround.png` 16:9）；參數設定直接繼承來源包內之 `concept.json`（體型面數對照、屬性、身高比例等）；`source_pack` 雙向回溯綁定。
  - **極致精簡與去冗餘（字數縮減 50%+）**：
    - 徹底拔除 2D 專屬之「畫風要求」（柔和卡通著色、深色描邊等）與「原創文化準則」（神祇命名限制等無效冗詞）。
    - 拔除相互衝突的 Gemini 2D 繪圖指令與水印自我檢查。
    - 移除原本重複出現兩次的「交付格式」區塊，整合為單一結構嚴密的檔案樹與 `manifest.json` 交付規範。
    - 單包模式直接計算並鎖定目標體型面數與貼圖預算，消除多餘的 5 行全級距查表雜訊。
  - **審查台與鍛造台雙向智慧路由**：成果審查台之一鍵「🧊 產出 3D Prompt」按鈕與面板衍生 3D 模型跳轉，自動依立繪主體類型（角色 vs 宙獸）自動路由至對應的 3D 任務；舊版任務包與 zip 升級引擎亦能自動辨別角色或宙獸並升級為對應的最新 3D 規格模板。

- 2026-11-09 · catalog@2.4.0 · template@(creature-concept@6.5.0, character-concept@4.3.0) · Prompt 全面極致精簡與去冗餘重構：
  - **移除對繪圖無效之冗餘資訊**：全面拔除標頭 meta、角色扮演口吻（「你是美術設計師」）、產出檔名、核心目的、資料庫父類分類鏈（如「植食恐龍 + 物質·礦物 →」）、打包規範與重疊之自我檢查清單。
  - **背景指引精簡化**：將原本冗長的 RGB 通道均等與規則說明濃縮為純粹的色彩數值與無色偏要求（例如「純中性灰 #808080 純色背景，平光無陰影、無色偏」）。
  - **三輪次結構重構**：各輪次 Prompt 集中於畫面規格、純視覺設定、演化差異或動作演出，字數縮減 50% 以上，提示詞密度與 AI 遵從度顯著提升。

- 2026-11-09 · catalog@2.4.0 · template@(creature-concept@6.4.0) · 調整生圖流程與演化模式 Prompt 注入機制：
  - **第一階段（幼年型態）免除演化 Prompt**：第一階段為原生初始型態，純粹依設計目標建立基因基準，完全不生成演化模式 Prompt。
  - **第二階、第三階與超載正面基準圖流程調整**：第 1 輪正面正交基準圖明確規範需先上傳前一階正面基準圖（Image-to-Image / Visual Reference），Prompt 專屬聚焦於基於前一階正面圖描述本階段的進化外觀（50% 鎖定面部五官/瞳色核心錨點，50% 破局突變）。
  - **其餘兩張視圖嚴禁加入演化 Prompt**：第 2 輪（正交三視圖合圖）與第 3 輪（全身戰鬥主立繪）嚴格以同對話本型態剛確立之第 1 輪正面圖為唯一基準，不加入前階參考圖或演化模式 Prompt。

- 2026-11-09 · catalog@2.3.0 · template@(creature-concept@6.3.0) · 導入去識別化宙獸形態演化突變模態（EVOLUTION_MODES）與 50/50 辨識度守恆 Prompt 指導規範：
  - **演化突變模態池（catalog@2.3.0）**：抽象出武裝著裝、姿態切換、元素披覆、合體牽絆、血脈返祖、破殼脫落、地標巨化、環境適應 8 大核心模態及對應正負向 Prompt 標籤，並實作 `C.resolveEvolutionPrompt()` 智慧推演函式。
  - **宙獸立繪任務選項與提示詞升級（creature-concept@6.3.0）**：任務新增 `evolution_mode` 下拉選項，Prompt 自動注入「50/50 辨識度守恆指引」（50% 鎖定面部五官/虹膜/原型剪影錨點，50% 劇烈破局外骨骼/氣場/肢體尺度）。

- 2026-11-08 · catalog@2.2.0 · 體型身長界線改以 cosmos_chimera `docs/design/creatures.md#體型級距` 為準（P5-08 A9）：S 0.3–0.6 m、M 0.6–1.4 m、L 1.4–2.5 m、XL > 2.5 m（上限 14.0 m 不變）；XS < 0.3 m 不變。體重／體脂範圍與 `forge.js` 抽樣中位數未改（中位數仍落在新區間內）。

- 2026-11-07 · tool@1.9.0 · catalog@2.1.0 · template@(creature-concept@5.0.0, character-concept@3.0.0) · 色系與基底上限調升、科幻機械父子類別追加、角色生平與宙獸生態圖鑑解說規範加入：
  - **色系與外觀基底上限調升**：角色服裝色系與宙獸外觀配色上限由 3 色調升為 4 色（1~4 色，多選 chips 與隨機權重配置）；宙獸外觀基底類別（base_parents）與外觀基底（bases）上限全面支援至 3 個（1~3 項多選組合）。
  - **科幻機械外觀基底擴充與子類化**：追加 7 大科幻機械獨立父類別（仿生機獸、機甲/外骨骼、重工/工程載具、航太/深空探測、能量/量子構裝、奈米/液態自律體、賽博/電子終端），並為各父類別原創設計 6–10 項單一具體子基底（共 53 項全新機械子類），強化機獸與科幻構裝體系。
  - **角色生平撰寫任務與格式加入 Prompt**：`character-concept` 模板升級至 3.0.0，要求 AI 依小說側寫風格撰寫 150–300 字的角色生平故事（涵蓋出身與身世轉折、性格展現與處事信念、與宙獸牽絆與收服道具淵源），並於 `concept.json` 新增 `biography` 規格欄位。
  - **宙獸生態圖鑑解說任務與格式加入 Prompt**：`creature-concept` 模板升級至 5.0.0，針對新生成宙獸要求 AI 依官方生態圖鑑/博物筆記風格撰寫 80–180 字的生態解說（涵蓋棲息作息、生理機制與屬性結合、與生態系/人類互動），已有設計定案者（如御三家）嚴格照抄既有 `dex_zh`，並於 `concept.json` 規範 `dex_zh` 欄位。
  - **御三家定案與載入角色交付包全面補齊升級**：御三家日月星三線全面補齊至 3 基底（導入科幻機械能量/仿生/賽博子類）與 4 色系；已載入角色（雨森澄羽、葉澄汐、洛恩）補齊 150–220 字小說生平傳記（biography）與 4 色服裝色系；實體交付壓縮包全數重封裝並同步至 `Art/_incoming` 與 `Art/_backup_v1`。

- 2026-11-07 · tool@1.8.0 · catalog@2.0.0 · template@(creature-concept@4.1.0, character-concept@2.2.0, model-rig@3.2.0) · 外觀基底大擴充、單一子類化、XS體型與組合、文化原型非人形轉化、命名格式規範與御三家全欄位補全：
  - **外觀基底父類別追加與拆解**：追加自然·星體、物質·珠寶、物質·礦物、造物·積木、裝備·兵器、裝備·防具；植物拆解為樹木/神木、花卉/多肉、草本/藤蔓、食蟲/肉食、蕈菇/真菌、水生/藻類 6 個獨立父類別；古生物拆解為獸腳恐龍、植食恐龍、翼龍/飛行爬蟲、古海洋爬蟲/巨魚、早古節肢/無脊椎、新生代史前哺乳 6 個獨立父類別；幻想生物按文化分拆為東亞神獸、歐洲奇幻、北歐/塞爾特、中東/西亞、美洲神話、海洋/極地、異界/異形 7 個獨立父類別。
  - **子類別單一化與差異擴充**：徹底移除斜線複合多種生物的子類別，全數拆為單一具體物種/裝備/實體，大幅增加跨類別差異與多樣性。
  - **體型變化加入 XS 與多樣組合**：加入 XS 體型（< 0.3m、3–5k tris、512² 貼圖），配套撫摸動作 `pet_xs` 與常態對數生成數值；擴充 14 種體型進階變化組合（涵蓋微型妖精、標準成長至泰坦巨靈）。
  - **文化原型非人形化轉化**：110+ 文化原型全面重寫為神話象徵、神獸聖物、自然天象、法寶神兵與精神意義，並在 prompt 明確規範「嚴禁生成為人形角色，必須動物化/獸化/構裝化」。
  - **角色與宙獸命名任務與格式規範**：Prompt 明確要求 AI 依原創命名格式生成中英文名稱（已命名定案者原樣保留），繁中名 2~4 字、英文名 PascalCase，並同步於 concept.json 格式規範。
  - **御三家全欄位補全**：補齊日月星三線 4 型態全部尺寸重量數據（幼/少/成/超載）、配色語言、象徵意象與精神意義、英文圖鑑文案、命名由來與超載必殺完整規格，定案型態 prompt 同步輸出完整概念欄位無遺漏。

- 2026-11-07 · tool@1.7.0 · catalog@1.3.0 · template@(creature-concept@4.0.0, character-concept@2.1.0, model-rig@3.1.0) · Prompt Forge 與成果審查台全面升級：
  - **Prompt 精簡化**：大幅移除與立繪生成無關的戰鬥系統規範、遊戲引擎細節、voice lines 等冗餘段落，使生成焦點回歸角色與宙獸立繪。
  - **色系多選機制**：角色服裝、頭髮色系與宙獸外觀配色改為 chips 多選方式；宙獸色系由屬性（elements）嚴格限定並排除不合屬性之配色。
  - **宙獸型態獨立與分開打包**：四種型態（幼年、少年、成年、超載）分開生成獨立 prompt、獨立交付包（`cr-*-<stage>.zip`），img-to-3D 獨立處理。
  - **審查台自動分組與型態切換**：依交付包名稱自動識別並聚合至同一個主體名冊項目，支援 `[幼] [少] [成] [超]` 快速切換與舞台型態按鍵切換。
  - **移至備份區時間戳**：審查台新增移至備份區功能，自動附帶 `YYYYMMDD_HHmmss` 時間戳記（`Art/_backup/<task_id>_<timestamp>`），支援一鍵複製 PowerShell 搬移指令。
  - **御三家超載型態補齊**：日線（鏡冕天鷺）、月線（夜痕蝕月狼）、星線（星蹄雷皇驥）完整規格納入 `gen_designed.py` 與 `designed.js`。

- 2026-11-07 · template@(character-concept@2.0.0, creature-concept@3.0.0, model-rig@3.0.0) · 精簡產出圖像為三種（主立繪、單張正面正交灰底、三視圖合圖）；宙獸 4 型態改為由大到小（超載 → 成年 → 少年 → 幼年）分輪推進，每輪對話嚴格只處理 1 個型態並等待「繼續」指令，img-to-3D 比照辦理。

- 2026-11-07 · tool@1.6.0 · template@(model-rig@2.1.0) · Prompt Forge 的 img to 3D prompt 生成管線（model-rig）：
  - 來源立繪包（`source_pack`）可直接自審查台讀入的立繪開發包（`cr-*` / `chr-*`）下拉選擇，並支援快捷載入範例與 Zip；
  - 新增「指定輸入 img」選項與視覺化縮圖點選列，可精確指定立繪包內特定視圖或立繪（如正面、三視圖、主立繪等）作為 3D 建模參考；
  - 成果審查台新增「🧊 產出 3D Prompt」快捷按鈕與雙向連動，一鍵帶入當前檢閱之立繪包與當前預覽圖片至 3D 管線；
  - 當綁定審查台立繪包時，企劃概念區塊自動帶入該立繪包 `concept.json` 內容，並支援一鍵解除關聯。

- 2026-11-07 · tool@1.5.0 · template@(creature-concept@2.1.0) · 新增「已設計項目」面板：`designed.js`（由 `gen_designed.py` 從 `Data/_incoming` 批次與 TERRA 文案產生，首批為 P2-08 御三家日月星 3 條線 9 隻）一鍵產出立繪 prompt 或 img-to-3D prompt；已設計時宙獸概念不隨機、主體 ID＝`line_id`、model-rig 不再自動猜 `source_pack`（改依 subject_id 找最新立繪包）。creature-concept 對含 `locked` 的概念加上「定案 id／名稱原樣照抄、每型態 `stage_moves`」段落（新增選填段落 → minor）。

- 2026-11-07 · tool@1.4.0 · template@(model-rig@2.0.0) · 全站按鈕樣式與排版修復（解決平台選擇、名冊工具、視角標籤、鎖定鈕跑版）；新增一鍵將舊版本立繪/3D 壓縮包升級為最新版 prompt 與規格格式功能（自動補齊常態生理數值、基底追溯遷移、招式特性圖鑑化與關聯 source_pack）；確保 img-to-3d 管線與 manifest 輸出必須回溯參照立繪包（source_pack）；成果審查台新增 2D 立繪 ⇄ 3D 成果雙欄對比視圖（參考 steel_vs_swarm 機體審查台）與 3D 分類分頁；審查台新增 Prompt 項目完整顯示分頁（角色與宙獸全欄位明細及原始 prompt）。
- 2026-11-07 · tool@1.3.0 · template@(model-rig@2.0.0, creature-concept@2.0.0, move-vfx@1.1.0) · `model-rig` 併入 `animation-set`（已退役）：image-to-3D → Blender → 綁骨 → 動作在同一個 prompt；立繪包從 Google 雲端硬碟 `project/cosmos_chimera/image_in` 讀取，成品 zip 上傳 `project/cosmos_chimera/3D_out`；新增批次模式（處理 image_in 全部立繪包，每包 task_id = `<批次 id>-<subject-id>`、manifest 加 `batch_id`／`source_pack`）。宙獸/招式/特性圖鑑獨立：creature-concept 的 `signature_move_idea`／`trait_idea_zh` 改為 `signature_move{move_id,…}`／`trait{trait_id,…}`；move-vfx 加 `move_id`，宙獸改為示範施放者。validate-art 接受 model-rig 內的動作檔與批次標頭。
- 2026-11-06 · tool@1.2.0 · catalog@1.2.0 · template@(character-concept@1.2.0, creature-concept@1.2.0) · 宙獸人形基底改為類人奇幻種族（精靈、矮人、獸人、龍人、妖精、天使、惡魔、水棲人、翼人、不死、傀儡、巨人共 12 種，舊版本人形追溯至精靈族）；擴充文化原型（110+）、戰鬥定位（14類）；追加文化時間線（含遠古神話至晶石賽博、太空歌劇、超弦維度等未來時間線）；角色人種與文化地區互相獨立並擴充至 18 種表型特徵；角色與宙獸共用文化地區與文化時間線；宙獸外觀色系與角色服裝色系合併共用（1~3色組合庫）；宙獸性情與角色性格合併共用特質庫。
- 2026-11-06 · tool@1.1.0 · catalog@1.1.0 · template@(character-concept@1.1.0, creature-concept@1.1.0) · 追加角色與宙獸參數（身高/體重/體脂率常態分佈、女角色罩杯、服裝/髮/瞳/宙獸色系、階層式外觀基底、全欄位手寫自訂與未知選項）；新增成果審查台（三欄排版參考 steel_vs_swarm 機體審查台，自動掃描 Art/_incoming、支援 Zip 讀取與一鍵解壓縮）。
- 2026-11-06 · tool@1.0.0 · catalog@1.0.0 · spec@1 · 初版：七個任務模板（character-concept、creature-concept、model-rig、animation-set、move-vfx、capture-vessel、culture-research，皆 @1.0.0）；seed 可重現隨機；任務標頭與 manifest 規格；交付路徑與解壓指令。
