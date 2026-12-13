---
name: blender-anime-character
description: 在 Blender 依核准多視圖生成或重製可編輯的日系 ACG 遊戲角色。用於全角色差異設定、捏臉與表情、分件換裝、衣髮物理、骨架動作、美術驗收及 BLEND、GLB、LOD、Unity 資產交付。
---

# 角色生成與重製 · BOTW-1

把核准設定、可編輯來源與遊戲中看見的結果逐一對上。以《曠野之息》的遊戲景別辨識、承重、接觸、節奏和動作可讀性作為美術標準。每次先確認要交付的能力，再決定驗收範圍。

## 接手與選路

1. 用 `tools.project_drive.project_drive_root()` 定位專案 Drive。從全角色接手索引、角色目錄的 `目前採用版本.json`、工作卡和未結項找基準。按完整 ID、SHA-256、格式與外部依賴核對本機、Drive 及所需備份。採用、試版、歷史證據分開。來源衝突先查清，禁止將舊 LOD 或舊動作包混進新版。
2. 新建先查 [名冊、角色差異與試版命令](../../../tools/acg-character/多角色生成.md)。重製先複製同版來源，保存原裝、素體、骨架、表情、動作清單和同鏡畫面。局部修正按[影響範圍](../../../docs/character-reviews/shared-review.md)重驗相依件。只驗收時維持輸入不變。
3. 在 `Art/_incoming/<task-id>/<角色ID>/` 工作。任務名用小寫英數起頭，可含連字號、底線。原件放 `baseline/`，腳本、比較、試算與紀錄放 `qa/`，核對後才將完整一組移入 `candidate/`。主檔為 `<角色ID>.blend`、`<角色ID>.glb`，需要低模時加 `<角色ID>_LOD1.glb`。保留同版附檔相對位置。
4. 先列委託範圍與缺口。整裝試播、可捏臉、可換裝、即時物理及引擎交付各自舉證。全角色生成從共用規格出發，差異只存角色設定。將缺件列入計劃，已採用整裝版可作外觀基準。

## 先做一組能驗證的樣本

按下表先跑一位角色、一套穿搭和少量代表動作。每一步都先看原始資料與實際匯出，再放大到全量。新建依序執行，重製從第一個受影響步驟起。

| 步驟 | 要做的事與通過條件 |
|---|---|
| 1　對圖 | 只用已核准正面圖、多視圖及設定文字。禁止開啟、取色、描摹、投影或引用主立繪及其裁切、改名檔。列明角色自身左右、比例、接觸點、衣層先後與遮擋。缺角度標待確認。看灰模正側背與斜視，再看正式材質。[製作與固定鏡位](references/character-production.md) |
| 2　素體和骨架 | 確認尺度、軸向、休息姿勢、關節中心與完整手腳。卸裝後連續屈伸，檢查肩肘、腕指、髖膝及承重。先讓動作在素體成立。[人體與服裝](references/body-and-wardrobe.md) · [骨架試裝](references/body-motion-fitting.md) |
| 3　頭部 | 先比頭型、臉頰、下顎與眼球位置。核對網格、骨名、形態鍵映射及髮根。實改參數至兩端、歸零、套表情和左右眨眼，轉頭檢查口型、眼神與接縫。預設臉和動作表情須可分離。[頭部與表情](references/head-and-expressions.md) · [接合](references/character-fit.md) |
| 4　紙娃娃 | 由承載件向外建模。先做一件可替換衣物、附屬件與身體遮罩，驗原裝、替換、卸下、還原及混搭。檢查物件擁有者、掛點、權重、內襯、封邊和被遮住的素體。先過[獨立換裝](references/body-and-wardrobe.md#換裝與空身素體實測)，再複用到全身。 |
| 5　衣髮與材質 | 逐件移除舊幾何、底圖殘影和重複滾邊。縫線對齊裁片，避免把姿勢皺摺光影畫進底色。按材質設定固定端、慣性、阻尼、限位、碰撞和回復。看急停與反轉，不以晃幅大小評分。[重製檢查](references/remake.md) · [接觸量測](references/contact-check.md) · [次級動態](references/motion-and-clearance.md) |
| 6　表演 | 涉及動作先讀 [BOTW-1 美術表](references/motion-art.md)。按意圖搭配表情、視線、呼吸和道具接觸。先試待機、跑停、跳落、翻滾及一個高風險互動，含接回。動捕查[重定向](references/mocap-retarget.md)，擴充動作用 [blender-game-motion-extended](../blender-game-motion-extended/SKILL.md)。 |
| 7　輸出 | 使用原有 [HTML 檢視器](references/motion-preview.md)，固定相機、曝光、材質和播放速率，同鏡切換動作與版本。比對基礎動作、完整清單、首尾、表情、事件與逐幀資料。重開 BLEND、重載 GLB，每種格式分列結果。 |

涉及人體、骨架、耳廓、髮型或軟物質力學，開工前讀 [Drive 參考庫](https://drive.google.com/drive/folders/1fT6z-m9BR4gUzXSKVKNLTLYBZZeJmGwT) 的 `pipeline/blender-anime-character/reference-library/README.md` 與對應原始章節，記錄來源、選樣和校準。通用素材只作結構及技術參考。

## 驗收、發布與交接

- 先用[共用工具](../../../tools/acg-character/共用角色工具.md)與角色 profile 做結構檢查。缺低模時可分別查完整模型的臉、骨架、換裝，單列缺件。通用程式用參數傳入部件、地標、骨名和材質，禁止套用另一角色的頂點序號或固定幅度。
- 依 [v8 驗收與輪替](references/quality-gate.md)建卡和更新證據。修前 `pre-repair`，同鏡修後 `record-round`，每輪 `progress`。依指定上限，預設同一缺陷連續四次無顯著改善即保留原分並轉項。各適用格須達[各自門檻](references/quality-thresholds.json)，副項加權至少 8/10。無證據保留待驗，未結缺陷阻擋完整放行。
- 分開報告自動篩查、完整原速目視、美術裁定和引擎實測。建模或精修附已檢查的循環 GIF，依使用者指定可改用原工具試播、影片或可重開的 Blender 場景。並行時分配互斥檔案及動作 ID，由主審合併並重測交界。
- 跑 `check 新卡 --phase local`。只有獲授權才發布，明列採用範圍。按[版本輪替與交付](references/quality-gate.md#版本輪替與交付)核對目的端 SHA-256、實際 ID 和試播，補登後跑 `check 新卡 --phase publish`。Unity 使用 `character_unity.py`，Blender 重匯和 Unity 實測分列。
- 記錄入口、指紋、依賴、實測範圍、未結項與下一步。按[重製檢查](references/remake.md)保留可修改來源、共用資源及回復依據，再依授權清理。
