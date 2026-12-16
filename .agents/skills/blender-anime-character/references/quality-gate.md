# 角色驗收短表

1. **整合**　每角固定 Art/_incoming/current/角色ID/。沿版才在 baseline 留原件，candidate 只放同版 角色ID.blend、角色ID.glb、所需 LOD 與依賴。試修放 qa。局部只測改處、相鄰件及最差姿勢，範圍不明或發布才全驗。
2. **看與測**　在 qa 放下表同名檔（如 overall.png、technical.json），從專案根執行。純外觀用 look，涉及動作改 motion。

```powershell
python tools/acg-character/quality_gate.py review 角色ID --prepare look
python tools/acg-character/quality_gate.py review 角色ID
```

兩命令間填 qa/review.json 的 reviewer、每列 result（pass／fail／pending）與 note（看見的差異或失敗位置）。換版重出 overall 與 technical，再 prepare。缺證或沒看留 pending，可繼續技術工作。

| 證據 | 通過條件 |
|---|---|
| reference、overall 圖 | 核准圖與匯出全身正斜側背並排，沿版再加改前同鏡。看比例、剪裁、整體色調與臉頸四肢明暗。正式外觀依[角色渲染標準](head-and-expressions.md#2-分離膚色光照與配件材質)核對全身與近景。 |
| worst 圖 | 並排[最能暴露問題的近景](character-production.md)與相鄰區。臉看表情與捏臉極值，衣看接縫和布料受力。記角度、差異與連動。影響整體觀感的缺陷未解或退步填 fail。 |
| technical 報告 | 重開實際輸出，核對依賴、變形、穿戴與接觸。全驗覆蓋委託格式、穿搭與片段。Unity 另記實測。 |

## 完整循環與逐層檢查
motion 加 playback 影片。逐段[原速看整裝全身](motion-art.md)，記片段、時段及觀察，看完才填 watched_1x=true。基本驗待機、跑、跳、蹲起、滾，擴充依委託。翻滾看起轉、起身與接回。

**穿模**　看實際交付景別，動作看整段 1×。遮住、短暫或放大才見且不影響整體者可 pass，在 note 記明。明顯穿出、閃爍、輪廓破壞、脫件或妨礙動作才 fail。未看留 pending。交面數只定位。軟材看起動滯後、接觸滑移、停下回穩，固定端不漂移。

3. **裁定**　待修沿用同一缺陷 ID。第三輪前換方法、補新依據，連三輪無改善停修，重開另附新證與理由。全驗後填 coverage=full，第二行加 --release。非零列出待修／待驗，禁止宣稱通過。授權發布另核對舊版備份與新版回讀雜湊，再依授權清理無引用試算，保留來源、腳本、證據與回復點。

修正時才用 pre-repair --begin、record-round（參數見 --help）。repair_defects 以列名對應 {缺陷ID: 該列失敗原文}。舊 v8 卡只用 check 複查。
