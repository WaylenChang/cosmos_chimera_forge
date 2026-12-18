# 角色驗收短表

1. **整合**　每角固定 Art/_incoming/current/角色ID/。沿版才在 baseline 留原件，candidate 只放同版 角色ID.blend、角色ID.glb、所需 LOD 與依賴。試修放 qa。局部外觀先測改處、相鄰件及最差姿勢。動態依[增量複驗與凍結](human-deformation.md#增量複驗與凍結)，範圍不明或發布須全驗。
2. **看與測**　在 qa 放下表同名檔（如 overall.png、technical.json），從專案根執行。下例為動作，純外觀改用 look。只有 GLB 時另留技術紀錄，短表缺同版 BLEND 須待驗，不得借用前版。

```powershell
python tools/acg-character/quality_gate.py review 角色ID --prepare motion
python tools/acg-character/quality_gate.py review 角色ID
```

兩命令間填 qa/review.json 的 reviewer、每列 result（pass／fail／pending）與 note（看見的差異或失敗位置）。換版重出 overall 與 technical，再 prepare。缺證或沒看留 pending，可繼續技術工作。

| 證據 | 通過條件 |
|---|---|
| reference、overall 圖 | 核准圖與匯出全身正斜側背並排，沿版再加改前同鏡。看比例、剪裁、整體色調與臉頸四肢明暗。正式外觀依[角色渲染標準](head-and-expressions.md#2-分離膚色光照與配件材質)核對全身與近景。 |
| worst 圖 | 並排[最能暴露問題的近景](character-production.md)與相鄰區。臉看表情與捏臉極值，衣看接縫和布料受力。記角度、差異與連動。影響整體觀感的缺陷未解或退步填 fail。 |
| technical 報告 | 重開實際輸出，核對依賴、變形、穿戴與接觸。涉及服裝蒙皮或素體變更時按 motion 驗[服裝骨骼權重](body-and-wardrobe.md#服裝骨骼權重)，記錄來源、例外與回放結果。全驗覆蓋委託格式、穿搭與片段。Unity 另記實測。 |

## 完整循環與逐層檢查
motion 附 playback 影片及[成品回放紀錄](motion-preview.md#成品原速回放)。逐段[目視判讀](motion-art.md)，記片段、時段及觀察，看完才填 watched_1x=true。基本驗待機、走、跑、跳、蹲起、滾，擴充依委託。翻滾看起轉、起身與接回。

**五指**　雙手逐指記錄腕掌事件、指節方向、蒙皮後指尖軌跡與異常時刻。合理靜止附動作理由。

**人體**　實質穿越一律 fail，缺測 pending。附[人體交叉檢查](human-deformation.md#人體交叉檢查)的範圍、結果及退步清單。

**一般衣物與非手持配件穿模**　看實際交付景別，動作看整段 1×。遮住、短暫或放大才見且不影響整體者可 pass，附玩家視角截圖與時刻。明顯穿出、閃爍、輪廓破壞、脫件或妨礙動作才 fail。未看留 pending。交面數只定位。軟材看起動滯後、接觸滑移、停下回穩，固定端不漂移。

3. **裁定**　待修沿用同一缺陷 ID。第三輪前換方法、補新依據，連三輪無改善停修，重開另附新證與理由。全驗後填 coverage=full，第二行加 --release。非零列出待修／待驗，禁止宣稱通過。

修正時才用 pre-repair --begin、record-round（參數見 --help）。repair_defects 以列名對應 {缺陷ID: 該列失敗原文}。舊 v8 卡只用 check 複查。

## 動作檢查欄位

持物動作必讀[真人操作與工具動力學](human-tool-motion.md)。先逐項查真人，再把手腕、前臂、五指、實物軌跡、重量、慣性和反作用力對照及缺證記入動作短表。

動作、轉場、持物試裝及相關修正必選 motion。執行上方 prepare 後，對照同版 technical 與回放填 qa/review.json 的 motion_checks。舊動作短表缺此欄時，按下表補齊同版證據或換版重建。純外觀 look 不代表動作通過。

| 欄位 | 填寫方式 |
|---|---|
| held、loadouts | 含任何持物就填 true，列角色版本、武器／盾／道具組合與片段對照記錄位置。純空手填 false 並說明範圍，持物專用計數留 null。 |
| wrist_reference、switches | 指向技術報告內雙腕基準與實測曲線、切換覆蓋表及重現參數。任一缺測留 null。 |
| mesh | [完整檢查](motion-source-coverage.md#持物與轉場)實際變形網格後才填 evaluated。只測碰撞代理、理想圓柱或掛點不可填。 |
| body_crossings、wrist_violations、finger_faults | 分別填人體自穿、腕部超限或扭曲、指骨或蒙皮異常的樣本數。 |
| held_body_crossings、grip_faults、equipment_faults | 持物專用。分列禁止的實物穿入、握持或配裝錯誤、裝備互撞等物理異常。雙手武器帶盾、任一手錯握均須記錯。 |
| finger_exceptions、exception_evidence | 持物時另計經複核的局部五指微穿。非零須指向逐筆明細，任何其他穿越不得扣除。 |

已知違規即使尚未掃完也填已發現數量並將 technical 標 fail。未測或無法確認留 null，實測無缺陷才填整數 0。review 檢查欄位及計數，網格求值與目視由驗收者完成。失敗或缺證時只阻擋通過，保留候選與重現資料繼續修測。展示缺同版 BLEND 時同樣按表報告缺陷，不宣稱正式驗收。

## 發布與清理

依授權範圍記來源版、備份與回復索引。逐檔回讀核對大小、SHA-256 及檢視入口，再更新採用索引並確認選版。使用者指定發布未通過版本時，採用與品質分列，保留限制。
清理先列可再生檔，排除發布與回復版、來源授權、動捕、重建依賴及驗證頁引用。限授權範圍，不跨接合點、不刪雲端備份。仍有依賴時可無損壓縮，前後核對雜湊。
