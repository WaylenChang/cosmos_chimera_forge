# 角色動作時間原點

[唯讀工具](../../tools/acg-character/character_timeline.py) 依每條軌的實際時間鍵報告片段範圍、活動軌起訖與固定軌。**不能直接刪 F0 或把 F1 整批前移。** 例如 30 fps 下 F0–36 有 36 個時間間隔，F1–36 有 36 個整格樣本。先確認匯出偏移、事件與循環節奏。

## 三組雙 GLB 實測

同一份 [158 動作規格快照](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/stage1/spec.json)，各檔 163 段，表內每列兩精度分布相同。四種欄位互斥，數字為片段數。指紋為完整／LOD1 SHA-256 前 12 碼。

|版本|F0 起有活動軌|固定 F0、活動 F1|F1 起有活動軌|全固定|指紋|
|---|---:|---:|---:|---:|---|
|葉第二階段採用|43|0|119|1|00126d580496／2b7f93e03d95|
|洛恩 R5 試版|144|18|0|1|e01415fbc9b9／e6e6f400b83b|
|雨森 su12 候選|37|0|125|1|53275be74a0a／623549f7affb|

- 葉兩精度首末一致，7 段權重鍵取樣時刻不同。左右襪涉及待機、長待機，左襪另涉及跳、滾、蹲起。內搭涉及 chr_pet_s、chr_throw_bead。這是查核提示，未比較外觀或批准暫緩片段。
- 洛恩重現[時序複驗](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/time5/README.md) 的 18 段，例如 chr_swim_move 的 F0 只有 5 條固定權重，25 條活動軌自 F1 起。另 108 段 F0 至 F(N−1) 仍有 N 個樣格。兩精度時間一致。
- 雨森兩精度時間一致，[候選版](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa/交接.md) 僅 chr_jump F0–40（規格 30）及 chr_roll_dodge F0–32（規格 20）三種長度解讀均不符，需回看動作與事件。

## 使用

```powershell
$base = "Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa"
python -B tools/acg-character/character_timeline.py "$base/r5/models/chr_protagonist_roen.glb" "$base/r5/models/chr_protagonist_roen_LOD1.glb" --spec "$base/stage1/spec.json"
python -B -m unittest discover -s tools/tests -p test_character_timeline.py
```

葉與雨森分別取 `Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/candidate`、`Art/_incoming/su12/chr_protagonist_amemori_sumiha/candidate` 的同名 GLB 與 _LOD1。可只傳完整檔。Python 介面 `audit_timeline(doc, binary, profile=None)` 接收 BIN 內容，`audit_file(path)` 或 `audit_pair(full, lod)` 直接讀檔，回傳 errors、warnings、facts。雙檔差異見 facts.differences 與 facts.track_differences。

時間子設定可指定 fps、epsilon、nominal_frames 或 end_frames。後兩者皆以片段 ID 對應數字。規格僅列 N 時用 nominal_frames，對照末幀、跨度、含端整格數，全部不符才提示。明定絕對末幀才用 end_frames 嚴查。CLI 的 --spec 採前者。缺片、雙檔末幀差或無法解碼列為錯誤。活動起點是有變化的局部軌的第一鍵，可能仍有持姿。分量跨度預設需大於 1e-6，線性或階梯旋轉先對齊符號，三次曲線有效非零切線保守列活動。未推斷 BLEND 原點、事件觸發或美術通過。
