# 全角色共用系統交接｜2026-12-12

[全角色共用待辦](shared-plan.md) · [主角葉專屬待辦](yeh/release-plan.md)

[三角色共用驗收流程](shared-review.md)彙整葉、洛恩與雨森的試修證據、重驗範圍與交付檢查。

操作見[多角色生成](../../tools/acg-character/多角色生成.md)。本輪為工程試版，未改採用模型。Art 下的實跑證據與壓縮包在本機，未隨 Git 發佈。

## 雙層服裝切面

[共同規格與套用條件](shared-review.md#雙層衣物切面)涵蓋外布、內襯及封邊。葉的[整合試播](yeh/handoff.md)驗證四件袖子與腕帶、上肢和蹲滾接力。原生變形後的切面可與靜止三角形不同。GLB 與 FBX 要獨立重驗，不能沿用本次數字。

## 三節手臂骨鏈試修

[共用扭轉分配函式](../../tools/acg-character/character_twist.py)與[輸入條件及驗收方法](shared-review.md#上肢旋轉候選)已納入工具清單。葉已實測 11 段，保留[試播副本與限制](../character-reviews/yeh/handoff.md)。洛恩和雨森仍需依各自的靜止骨架及原生蒙皮回查，尚未套用葉的調整。

## 蒙皮與格式差異

[掃描器](../../tools/acg-character/character_skin_turns.py)已納入共用工具清單。[三角色、六份 GLB 報告](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-balance/README.md)以共同影響同一頂點的父子骨定位原生蒙皮風險。結果保留完整來源指紋和秒區間，依角色、穿搭與格式分別裁定。葉的原生突跳與 GLB 袖口問題分開追蹤，未更換 Unity 匯出品。

## 葉的右袖整合試版

[最新三格式與回放](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard/README.md) · [原生落地動作庫](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/landing-seam/LIBRARY.md) · [Unity Assets](../../Art/_incoming/yw3/Assets/) · [核對紀錄](unity-freshness.md)

原生與 GLB 各依實際蒙皮製作開包右袖修正。兩裝 F44、原裝 F46 仍有肘部可見取樣。落地與提前取消另有專用動作，未替換全域待機。Unity Generic 增加可選形態鍵曲線匯入，未測 Unity。

## 歷史試版 · 包蓋拆面

[三格式與回放](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/README.md) · [Unity Assets](../../Art/_incoming/yw2/Assets/) · [核對紀錄](unity-freshness.md)

已整合雙轉場、蹲滾、髮束與吊杯次級動作、開包手勢及分裝拆面。主模型和 163 段 Generic FBX 已經 Blender 重匯，未執行 Unity。仍需處理右袖穿插、原生末段接地和提前取消。原生外底與 GLB 靴底分別量測，詳見[格式差異](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/cross-floor/README.md)。

## 歷史試版 · 葉雙轉場

[模型與影片](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/README.md) · [Unity Assets 目錄](../../Art/_incoming/yw1/Assets/) · [FBX 版本核對](unity-freshness.md) · [時間軸](timeline.md)

雙轉場修正版本的主 FBX 和全部 163 段動畫已重匯。121 骨、80 份蒙皮網格、382,810 個有權重的頂點。這批以完整 GLB 的單套穿搭輸出 Generic 骨架動畫，不含原生取消配對、動態換裝、表情動畫、布料物理或 LOD1 FBX。未執行 Unity。舊的雙片段示範包僅留作測試。

## 可共用的部分

[全角色清單](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-profiles/roster/roster.json)涵蓋特徵表 75 人及另外 5 個目錄。葉、洛恩、雨森有底稿，其餘 77 人有 starter。80 份離線與掛載設定逐位元組一致。16 人有直接模型，64 人未找到散檔，尚未查封存內容。離線不推斷模型存在。新角色先綁定底稿、比例和骨名，再設定臉部地標、表情語意、衣槽及物理需求。MPFB 從零建模尚未實跑。

[葉](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-profiles/yeh-combined/receipt.json)與[洛恩](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-profiles/roen-combined/receipt.json)均以 jaw_width 0.03 及個別穿搭製作雙精度 GLB。原生試版只增加可歸零下顎控制。臉型與換裝可同時派生，尚需逐角色實測[表情與髮根](face-system-audit.md)、[紙娃娃](wardrobe-system-audit.md)及[次級運動](yeh/secondary-motion.md)。[骨架分析](skeleton-dynamics.md)與[玩家參照](gameplay-reference.md)保留原速目視和人體動力學要求。葉的右手、翻滾另有試修，未合入本包。

## 本機交付

[Unity 試版包](../../Art/_incoming/Unity-Characters.zip)內含 2 主模型、4 骨架動作、2 清單及可選 Editor 助手，已核對 ZIP CRC、逐檔內容與 FBX 雜湊。預設 Generic。每人 chr_idle 60 幀間隔、chr_run 22 幀間隔，30 fps。

| Blender 5.2 重匯 | 骨數 | 蒙皮網格 | 內嵌影像 |
|---|---:|---:|---:|
| [葉](../../Art/_incoming/yeh-unity/blender-readback.json) | 121 | 78 | 23/23 |
| [洛恩](../../Art/_incoming/roen-unity/blender-readback.json) | 79 | 78 | 24/24 |

未執行 Unity。包內不含即時換裝、臉部動畫、布料模擬或物件動畫。Avatar、材質外觀、接觸及演出品質仍須分別驗收。

[清理紀錄](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-profiles/cleanup-20261212.jsonl)列出本機 89 個重複或中間輸出，共 29,043,003,387 bytes。舊測試紀錄可能引用已清除的個別試算模型，重現時以保留的腳本、來源和設定另建新目錄。

## 三份清理清單合併複核

| 範圍 | 移除檔數 | 清單位元組 |
|---|---:|---:|
| [共用與葉的中間輸出](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-profiles/cleanup-20261212.jsonl) | 89 | 29,043,003,387 |
| [洛恩可重建快取](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/r5/clean.csv) | 959 | 3,288,656,812 |
| [雨森舊試版、舊 FBX 與快取](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa/清理清單.csv) | 323 | 8,295,023,072 |
| 合計 | 1,371 | 40,626,683,271 |

依清單原檔大小合計 37.84 GiB。移除路徑不重複，複查均已不存在，雨森另列 keep 的 519 項全數存在。清單大小未計檔案系統壓縮與後續新產出。[洛恩 R5](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/r5/驗收經驗與成果.md)與[雨森 m7](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa/暫停交接.md)各自留存，尚未正式放行。

後續雙轉場整合另清理 2 份單段中間 GLB，1,041,014,944 位元組。已用採用原檔及[兩段各 96 位元組的差異](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/wrist-export/stage2/rebuild.json)驗證可重建。這兩份屬後續試算，未計入上表。
