# COSMIMERA 人物角色生成技術分析：A、C、D 方案

日期：2026-12-01｜狀態：研發提案，尚未實作或核准變更正式管線

## 1. 摘要與決策

在既有 Astra／GPT-6.2 訂閱與 Google AI Pro 可用 Colab 額度內，不購買 Image-to-3D API。推薦以 A（參數化人體）作為標準人形底座、C（Blender Python）作為可重現的造型與裝備建構層，最後形成 D（混合模組化）後端。D 的外部開源生成模型是選配，非必要依賴；若「只用 Astra」也排除其他模型權重，仍可使用 A+C 的純幾何混合實作。

依 [README](../../README.md)，2026-11-27 起主角／可控英雄保留 Prompt-to-Image → 立繪審查 → Image-to-3D（AI + Blender）→ 最終驗收。Colab 已自正式管線移除，路人及訓練家 NPC 由遊戲端 NpcMeshes 生成。本提案不恢復已移除的管線、不修改 NPC 系統，也不更動既有 Prompt、Schema、動作 ID 或審查狀態。Colab 僅作離線研發沙盒。

## 2. 比較矩陣

| 項目 | A 參數化 | C 程式化 | D 混合式 |
|---|---|---|---|
| 人體解剖與變形 | 高，模板約束 | 取決於腳本與拓撲 | 高，保留底座 |
| 立繪還原 | 中，需調整 | 中，依造型複雜度 | 高潛力，仍須人工驗收 |
| 異形／機械角色 | 低 | 高 | 高 |
| 可重現性 | 高 | 高 | 中高，需鎖定模型與素材 |
| 初始工程投入 | 中 | 中高 | 高 |
| GPU 依賴 | 低 | 低，渲染可選 GPU | 可選；生成模型較高 |
| 額外授權／API 費 | 無，核心資產限定 | 無，自製素材 | 無付費 API；各模型授權另查 |
| 建議用途 | 標準主角身體 | 裝備、機械、風格化造型 | 完整主角及英雄資產 |

此為工程判斷，非實測跑分或社群統計。

## 3. A：參數化人體生成

### 作法
使用 MPFB 2（Blender 原生 MakeHuman 外掛），以核准立繪作為尺寸、體型、五官、膚色與髮型參考。由 Astra 產生可驗證的參數映射及 bpy Adapter：載入底網格、套用 morph targets、配置眼睛牙齒及頭髮、選擇骨架、匯出中間 Blend。先固定模板拓撲，再調整外形；不以直接網格重建取代已有權重。人形比例超出模板能力時轉 C/D，不強行套用。

### 優勢與風險
模板有利於 UV、骨架、權重及表情形變重用；不同體型共用動畫的前提仍是骨架映射與姿勢測試。高度動漫化五官、非人類肢體、特殊比例需要額外造型。MPFB API 與 Blender 版本可能變動；先驗證 headless 初始化，未成功則使用預先建立的合規底座。不得把歷史個別角色模型直接冒充新設計；通用底座使用方式是否符合現行「全新設計」規約，需維護者核准後才進正式交付。

### 資源
- [MPFB 原始碼](https://github.com/makehumancommunity/mpfb2)、[Blender 外掛](https://extensions.blender.org/add-ons/mpfb/)、[官方文件](https://static.makehumancommunity.org/mpfb.html)。
- [MakeHuman](https://github.com/makehumancommunity/makehuman)、[授權說明](https://www.makehumancommunity.org/about/license.html)、[MPFB 授權全文](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md)。
- [MPFB MCP（選用）](https://github.com/makehumancommunity/mpfb-mcp)：本機 Agent 控制橋接，依其安裝文件核對 Blender 版本與安全邊界，非 Colab 必要元件。

核心資產 CC0，MPFB 程式 GPLv3、MakeHuman 程式 AGPL；第三方服裝、頭髮、貼圖需逐件核對，不把外掛程式碼直接混入遊戲執行期。

## 4. C：Blender Python 程式化建模

### 作法
Astra 依核准立繪與 parameters.json 產生參數化 bpy 腳本。將頭部、軀幹、手腳、頭髮、衣褶、裝甲及裝飾拆為有語意的建模模組。利用曲線、截面放樣、鏡像、細分、布林、Geometry Nodes、雕塑或模板形變，建立可編輯的網格。機械部位採硬表面與剛性骨骼；柔性部位採連續拓撲、關節環線及蒙皮。以 UV 展開、程序材質、貼圖烘焙完成 PBR。

範例執行方式（尚未實作的腳本）：
```bash
blender -b -t 4 --python build_character.py -- --spec parameters.json
```

### 優勢與風險
無模型推論費用、可固定 seed、易於版本比較。對機甲、耳尾、裝甲與規律造型尤其實用。但精細人臉、手部、衣褶與毛髮需要較高建模能力；禁止只用球體、圓柱堆疊充當正式成品。布林與 remesh 可能破壞拓撲，須修復變形區域，不能以 Decimate 取代 retopology。

### 資源
- [Blender 下載](https://www.blender.org/download/)、[Python API](https://docs.blender.org/api/current/)、[命令列](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html)。
- [Geometry Nodes](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html)、[Rigify](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/index.html)、[Data Transfer](https://docs.blender.org/manual/en/latest/modeling/modifiers/modify/data_transfer.html)。
- [Blender glTF 匯出](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html)、[meshoptimizer](https://github.com/zeux/meshoptimizer)、[glTF Validator](https://github.com/KhronosGroup/glTF-Validator)。
- [Poly Haven](https://polyhaven.com/license)、[ambientCG](https://ambientcg.com/index.php)：免費 CC0 材質來源，使用前記錄個別素材來源。

## 5. D：混合模組化角色生成（推薦目標）

### 架構
核准立繪 + 外觀參數 → 解剖分類 → A 人體底座或 C 非標準底座 → C 衣物、髮型、裝甲與裝飾 → 選用開源 3D 生成配件 → 網格清理及貼合 → 骨架與權重 → 材質 → GLB/Blend → 審查台。

人體、頭部、髮型、服裝及裝備以語意模組拆分；以固定骨架、局部座標、貼合基準及相容性規則連接。軟服裝以權重轉移、適度留量與碰撞測試處理，硬裝甲以適當骨骼或掛點連接。遮蔽人體面只在可重現且不影響替換裝備的情況下處理。原始生成網格保留為中間件，不能直接宣稱 game-ready。

### 選用的開源模型（若允許 Astra 以外的本機推論模型）
| 工具 | 用途 | VRAM 參考 | 限制 |
|---|---|---|---|
| [TripoSR](https://github.com/VAST-AI-Research/TripoSR) | 單圖配件／原型 | 約 6GB | MIT；細節、背面及拓撲仍需修正 |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) / [權重](https://huggingface.co/microsoft/TRELLIS.2-4B) | 高品質配件與 PBR | 24GB 起 | 核對 GPU 架構、相依套件與權重授權 |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) | 非標準生物骨架與蒙皮候選 | 約 8GB 起 | 骨架階層、權重及現行動作契約須重新驗證 |
| [Hunyuan3D 2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) | 幾何／貼圖比較候選 | Shape 10GB、Paint 21GB、完整 29GB | 自訂社群授權有地區及使用限制；不列預設商用依賴 |

容量僅作規劃，不是 Colab 實測；T4 即使容量足夠也可能因 GPU 架構、CUDA 或 attention 套件不相容而失敗。模型權重、程式與相依資源各自核對授權。無可用 GPU 時退回 A+C，保持完整流程可用。

## 6. 與現有專案接合

以 [03b Blender Prompt](../pipeline/03b_blender.prompt.md)、[目錄契約](../pipeline/DIRECTORY.md)、[資料邊界](../STORAGE_BOUNDARY.md)、[角色設計指南](../character_design_guidelines.md) 為準。現行 03b 規定角色 151 個動作、10 類武器共用組、7 槽裝備掛點、sw_* 彈簧骨、Idle_Art 等；動作名稱及事件不得因選用 Rigify 而更名。將控制骨架與匯出變形骨架分離，建立骨骼映射，必要時 bake 動作。不得以少量驗證動作冒充全量交付。

研發中的中介設定建議包括 character_id、seed、backend、template_version、body_parameters、modules、rig_mapping、source_portrait_reference、tool_versions、license_sources。它不是對現行 parameters.json 或 manifest 的變更提案；正式介接前應以 Adapter 對照既有欄位，避免另建互斥資料模型。

正式交付維持 models/<asset_id>.blend、models/<asset_id>.glb、rig/、animations/、previews/、manifest.json；沿用既有圖鑑關聯、來源立繪審核及資產版本規則。review_viewer.json 若使用，依 README 設定相對路徑、模型 SHA256、實際動作及預覽。個別角色資產、工作 Prompt、審查結果存 Drive，GitHub 僅存通用文件、程式及模板。不提交模型權重、個別角色資料或憑證。

## 7. Google Colab 運算與費用控管

- [Colab](https://colab.research.google.com/)、[官方 FAQ](https://research.google.com/colaboratory/faq.html)、[Google AI 方案](https://one.google.com/about/google-ai-plans/)。
- Google AI Pro 是否包含及尚餘多少 Colab 額度，以帳戶實際顯示為準；不保證 T4/L4/A100 或固定時數。
- A/C 預設 CPU；D 選用 GPU。啟動時以 nvidia-smi 檢查 GPU，再檢查框架／CUDA 版本。每個模型採獨立環境，固定版本與權重校驗值。
- 測試中間件寫入 Drive 的獨立研發目錄（位置待核准）；每階段 checkpoint；不碰正式資產，不把 Drive 授權資訊輸出至公開日誌。
- Astra 以既有對話或 Coding Agent 產生腳本、分析渲染圖，使用者觸發執行；不預設 Colab 可免費呼叫 GPT API。無人值守 API 需另行核准與估價。
- 額外工具/API 授權預算目標 NT$0（既有訂閱、運算、硬體及人力非零成本）；額度不足時暫停或走 CPU，禁止自動購買額度。

## 8. 分階段驗證

| 階段 | 工作 | 通過條件 |
|---|---|---|
| P0 | 固定 Blender/MPFB 版本、建立同一核准立繪的比較樣本 | 確認 CPU 可重跑及現行骨架契約 |
| P1 | A：標準人體、臉型與骨架 | 六視角、GLB 重匯入；Idle/Walk/Run 等現行對應 clip 的冒煙測試 |
| P2 | C：髮型、衣物、硬裝甲及非標準部件 | 模組可替換、無明顯穿模、相同 seed 可重現 |
| P3 | D：組合 A+C，選配 TripoSR 或 TRELLIS.2 | 與同一立繪比較；記錄修整時間、失敗率及 GPU 用量 |
| P4 | 正式交付候選 | 完整現行動作/掛點/事件、manifest、預覽與人工驗收 |

比較時固定立繪、相機、材質風格及驗收條件，至少涵蓋標準人形、特殊服裝及非標準造型三類樣本。記錄每個後端工時、峰值 VRAM、GPU 分鐘、三角形數、貼圖記憶體、穿模幀數、失敗重試、人工修整時間及主觀立繪一致性。初始效能預算（例如 15k–50k triangles、2K 貼圖）僅作試驗參考，最終取遊戲專案現行規格。

驗收要求：六視角無破面、錯誤法線及離體，關節有效，權重正規化且無未綁定頂點，動作關鍵幀無明顯穿模；GLB/Blend 重開後材質、骨架及動畫正常。LOD 簡化後再測變形。視覺 AI 輔助檢查不能替代幾何驗證及人工核准。

## 9. 建議結論及待確認事項

優先 P0/P1，建立穩定 A 底座，再用 C 實現服裝與特殊造型；D 的開源 AI 配件後端只在 GPU、授權及品質驗證通過後啟用。若只允許 Astra 一種 AI 模型，D 採 A+C，不部署額外權重。此路線保留現行角色 Image-to-3D 的立繪導向，不會把文字生成的粗略人形當正式成果。

待決：通用模板是否准許、研發 Drive 隔離位置、目標遊戲效能預算、骨架映射及相依版本。本文尚未安裝或運行 Blender/Colab、尚未驗證模型授權的所有相依項或實際產出；不代表已修改正式管線或完成遊戲資產。

## 現有實作與建模入口

[共用 ACG 生成器](../../tools/acg-character/build.py) 已使用 MPFB 參數與骨架建立人體，再用 Blender 腳本建立髮衣，具備本文 D 的 A+C 組合。個別角色也可能由截面網格起建，判定時應追溯該候選的來源及後續編修。上述工程比較尚待同條件實測。

實作沿用[角色建模技能](../../.agents/skills/blender-anime-character/SKILL.md)的一套流程，由同一素體依序完成部件、試裝與動作複驗。後續比較以該角色基準和本輪候選為一組。
