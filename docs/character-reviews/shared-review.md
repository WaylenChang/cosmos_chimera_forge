# 三角色共用驗收流程

[葉澄汐](yeh/handoff.md)、[洛恩 R5](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/r5/驗收經驗與成果.md)、[雨森澄葉 m7](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/README.md)各保留自己的採用版、候選版與未結項。共用檢查方法，骨名、接觸面、服裝槽位、時間原點與修正量依角色決定。

## 雙層衣物切面

袖口、裙襬等成對四邊形網格先分開統計外層自交、內層自交、層間相交、縫邊及人體接觸。兩層同權重仍可能因四邊形對角線錯開而相交。使用動畫當下的求值後三角形，保留對應原面 ID。切面不同時，三角形對數與原面對數都要報告。

[character_shell.py](../../tools/acg-character/character_shell.py) 適用於頂點依外層、內層成對排列且反向繞序的網格。只在隔離副本呼叫 `align_shell(mesh, preserve_faces=exclusions)`。預設對齊內襯，連同 UV 及角點屬性循環排列外層角點。排除任一面會同時保留該對。網格含自訂法線、不支援的角點資料或配對不完整時停止。沒有成對拓撲的衣物須另作處理。

保護接觸區時，可用同一單位的求值後四角座標與最近表面距離呼叫 `clearance_bounds`。中心到最近皮膚三角面的距離減去最遠角點半徑，是兩種切法共同的距離下界。`protected_faces` 保留任一姿勢下界未超過指定餘裕的原面 ID。此方法不能判定內外、推斷未取樣幀或省略跨動作驗證。[葉的距離試驗](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-clear/README.md)記錄限制。

[葉的雙裝實測](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/sleeve-shell/README.md)說明選面、留出複驗及試播。逐件核對形態鍵、骨權重、UV、材質、法線方向、接觸與輪廓。總量下降仍要查新交會，換裝及匯出格式各自驗證。

## 共權重蒙皮檢查

在原速目視後，用 `python -B tools/acg-character/character_skin_turns.py 來源.glb 新報告.json` 對完整與 LOD1 各跑一次。先核對來源指紋與 skipped，再以動作、骨對、秒區間合併複驗。只掃描當前匯出器的四影響浮點權重與直接父子骨。LINEAR 的相對旋轉跨越半轉可能讓原生保體積蒙皮翻面，STEP 只表示離散鍵改變。不要由警示推論 GLB 或 FBX 也跳動。

[三角色實測](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/arm-balance/README.md)各 163 段。葉 11 段、洛恩 12 段、雨森 14 段，兩級結果分別一致。葉已回查原生雙裝，另兩角仍只定位。複驗先比骨點和共權重頂點在兩種次幀步長的位移，再用相同姿勢切換線性蒙皮作對照。修後查三角面積、皮膚與衣物相交、相鄰幀和全裝回放。只壓低位移可能使衣物塌陷。

## 上肢旋轉候選

若三節剛性骨鏈某節跨過相對綁定姿勢的半轉，先核對角度與手部軌跡。[character_twist.py](../../tools/acg-character/character_twist.py) 的 `redistribute(rotations, axes, times, width=3., margin=.036)` 可試分配上臂與前臂的軸向扭轉，回傳三節局部四元數與兩節扭轉量（弧度）。限相鄰關節偏移固定、無非均勻縮放且首末可落在同一旋轉分支的骨架。輸入為逐時點、逐骨的 WXYZ，與 GLB 的 XYZW 順序不同。每段的單位方向分別以父、子靜止座標表示。width 沿用時間軸單位，margin 為四元數純量的試算餘裕，兩者都不作為美術門檻。

用[葉的實例](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/skin-bridge/README.md)核對完整流程。先複製動作，再以更密的非原鍵時點重驗世界姿勢、手指與接觸物、關節速度和首末。保留原骨權重時，軸向轉動仍會改變皮膚與袖子。雙裝需查同側衣物自交、皮膚、相鄰配件、面積及完整連播。只驗局部骨鏈不可推及整個角色。

## 一輪如何排程

1. **鎖版**　同一 ID 鎖定 BLEND、完整 GLB、LOD1 的 SHA-256、採用收據與工作卡。標明展示片、循環、過渡、事件與目標穿搭。工具輸出到新位置。
2. **先查便宜且能改變決策的證據**　先跑結構、旋轉折返與時間軸。查手掌方向、前臂、腕和末端，查雙足底及跨圈速度。隔離骨架前保存約束與父子關係，與完整場景對照代表幀。位置或時序不符立即回原場景。
3. **分工試修**　一人改骨架，一人驗衣髮及鄰件，一人核事件與切換。分開寫候選。小範圍先在記憶體試算，留合格者的參數和補丁。整合時核對共同來源及改動軌道，相同軌道衝突需重解。整合版只做一份三格式輸出。
4. **由疏到密**　整幀與半幀定位，對高速、變向、接觸或漏檢區加密。先測問題窗口兩側、兩穿搭與兩精度，再擴到完整片段、相鄰動作與取消。查相交、包含、握距、滑移、拉伸和速度變化。多層衣物同查鄰件。分開查手套與手指皮膚，腕心位置固定也要看掌向。依實際形態權重重建幾何，若檢視器省略目標，回讀網格驗證。
5. **驗整合交付**　候選重開後核對未動的範圍及已改的效果。逐片 1× 全身連看、循環跨接、玩家參照及五欄判讀依 [BOTW-1](../../.agents/skills/blender-anime-character/references/motion-art.md) 記錄。保留失敗例與未看區間。最後用同版輸出 FBX，核對來源和實際重匯。來源變更後重新判定舊包是否仍相符。
6. **清理**　保留採用版、最新可重建候選、腳本、修正參數、版本指紋、代表畫面與量測。清理前核對重建依賴和仍有用的快取，移除項逐檔列清單。避免按資料夾或日期整批刪除。

## 蒙皮與動作切換

- 以實際蒙皮後的畫面和接觸判斷問題。原生保體積與 GLB 線性蒙皮分開解。深彎處用帶阻尼的反算限制位移放大，另驗袖口、衣物自交、姿勢混合及退出。量測單位、同版開檔及回放範圍見[葉右袖](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard/README.md)。
- 綁定動作前記錄未播放的屬性。補登新軌時保留原始預設值。存檔重開再從修正峰值切到不含該軌的待機與跑步，觀察驅動器是否歸零。分開測原生 NLA、檢視器直接切換與遊戲端混合。
- FBX 內有形態鍵仍須另查逐段曲線。匯入端可能重命名，依重匯後的實際名稱、形態序列和網格辨識，無唯一對應便停止。[Unity 形態工具](unity-freshness.md)保留原始骨片段。

## 格式和穿搭差異

- 換裝沿用相同三角面索引但位置資料不同時，先查 character_wardrobe 的 shared_indices。優先看接觸區，對照原生拆面與兩裝實際變形。只有確認差異造成問題才拆索引。葉的[包蓋](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/README.md)只改 46 面便消除 74 個手部交會時點，其他共用項保留。
- 先列各格式真正參與接觸的表面，再量測進入近地區間的時機、最低點和離地時機。葉的[原生外底與 GLB 靴底](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/cross-floor/README.md)結構不同，照搬原生抬升量會讓兩跳晚約 428 ms 接近地面。保留格式差異與對照量測，避免重複補償。

## 哪些可以省時間

| 實測 | 決策 |
|---|---|
| 洛恩 18 段固定軌從 F0 開始，活動軌從 F1 開始。葉潛移 F0–40 循環，F1 是有效接入相位。 | [先查時間](timeline.md)，不按總幀數砍首鍵。採樣頻率和世界座標須相同。 |
| 葉跑接跳在 50 ms 內轉腕約 348°，腕中心位置不變。洛恩跑停還有上臂急轉。 | 累計短窗轉角，同查末端方向、上下游關節和手套。數值警示先定位，再看實際姿勢。 |
| 雨森 F47.90625 仍有髮包交叉，開包減少背帶伸長卻新增袖口交叉。葉 F46 手套全在包內，表面相交可為零。 | 加密只用於風險窗。用相鄰網格、包含檢查與實際畫面反證。其他角色不能沿用雨森的 26°。 |
| 雨森 m7 對應的舊 FBX 來自 h05。洛恩 R5 刻意排除 Idle_Art。 | [驗 FBX 版本](unity-freshness.md)時分列來源、明確排除、缺漏與引擎狀態。檔數相同也要核指紋。 |

## 共用入口

從專案根目錄執行。範例以葉第二階段試版為對象，替換設定與版本目錄即可用於其他角色。

```powershell
$t = "tools/acg-character"
$root = "Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi"
$qa = "$root/qa/botw-basic"
python -B "$t/character_profile.py" check "$t/specs/profiles/yeh.json" --candidate "$qa/paired" --baseline "$root/candidate" --timeline --out "$qa/paired/recheck-01.json"
```

第一次驗收省略 `--baseline`。一般快速結構檢查可省略 `--timeline`。兩項同用時，核對的是同一對 GLB 的指紋。現有設定與可調欄位見[多角色生成](../../tools/acg-character/多角色生成.md)。

| regression.scope | 接下來先做什麼 |
|---|---|
| identical | GLB 逐檔指紋相同。先查來源、設定、原生與既有缺證。 |
| motion | 只有可辨識的動畫輸出區變更。按 priority_clips 聯集重驗，再查相鄰動作、接觸、換裝、事件和轉場。 |
| full | 有模型、時間、事件、共用區或無法界定的變更。安排完整複驗。 |

此分流只排優先順序，不產生通過判定。只比較同一 ID 的同布局、自含 GLB。對不支援的格式先核對原始檔。未涵蓋 BLEND、外部貼圖、引擎設定、第三方擴充語意或玩家視角。即使只改兩軌也要核對整體交付，未看或未測的項目不自動繼承通過。
