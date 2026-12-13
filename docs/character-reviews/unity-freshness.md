# 三角色 FBX 來源核對

2026-12-12 本機唯讀檢查。**初查三套舊包時，只有洛恩 R5 的 uf/w 可與指定版本配套。葉的新增試版另列下方。** 所有主模型及單段 FBX 的檔名、大小、SHA-256、清單和 Blender 回讀結構都符合各自的收據。這裡核對現有產物，未啟動 Blender 或 Unity。三人都缺 Unity 實機匯入、Avatar、材質及動作播放驗收。

|指定三格式|套件 / 收據|動作覆蓋|來源檔雜湊前 12 碼，收據 → 指定|裁定|
|---|---|---:|---|---|
|[雨森 m7](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa/暫停交接.md)|[f5](../../Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa/f5/receipt.json)，164 FBX|163/163|完整 GLB，778bd007dd50 → 33995344fb69|舊版 hair/h05，動作數相同仍須重匯出|
|[洛恩 R5](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/r5/models.json)|[uf/w](../../Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa/uf/w/README.md)，163 FBX|162/162|BLEND，7e2654bae403 → 7e2654bae403|來源相符，按交付範圍明確排除展示定格 Idle_Art|
|[葉雙靴避讓三格式試版](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge/PASS-COPY.md)|[yeh-unity](../../Art/_incoming/yeh-unity/receipt.json)，3 FBX|2/163|完整 GLB，aa9ebbd6d480 → d9f3486a800e|舊版 yeh-combined，僅 chr_idle、chr_run，缺 161 段|

雨森 f5、洛恩 uf/w、葉 yeh-unity 的既有 Blender 回讀各記錄 113、78、121 骨。各組用同一批次的三檔逐一核對來源證據。FBX 匯出器每次只讀其中一個模型，其餘兩個檔案提供版本邊界。葉的 floor-copy 只有原生，未將它擅配其他版本 GLB。葉另比對[第一階段採用版](../../Art/_incoming/20261211-yeh-full-motion/chr_protagonist_yeh_chengxi/qa/delivery-readback.json)和[第二階段採用版](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/手冊開合定稿試配三格式採用.json)的完整 GLB，前 12 碼分別為 5814e9d153b0、00126d580496，兩次都拒絕配用 yeh-unity。另查[洛恩舊示範包](../../Art/_incoming/roen-unity/receipt.json)，來源為 roen-combined，僅 2/162 段，不能代替 uf/w。

## 何時重建

- 來源已變更或缺動作時，從該次三格式選定的一份 BLEND 或 GLB 重新匯出，保留舊收據。洛恩 R5 現有範圍可直接進 Unity 驗證。若版本仍在調整，可先試匯少量動作，報告須註明試匯範圍。
- [檢查工具](../../tools/acg-character/character_unity_freshness.py) 讀取可信版本證據，重算三格式 SHA-256，比對兩個 GLB 的動作集合。再根據 chr_ 身分及 clips.json 重建預期路徑，核對 receipt.json、實體 FBX、.unity.json 與 blender-readback.json 的來源、模型路徑、綁定、動作名稱和幀範圍。只認既有匯出器的原生檔名及相同起訖幀。複製整包改路徑也會擋下，請分辨「路徑不同」與「來源內容不同」。
- 舊 v1 收據未簽入 Blender 回讀檔雜湊。下列 --readback-sha256 是本次從現有回讀檔記錄的基準，能檢出之後的替換，無法追證原匯出當時的回讀檔。新產生的收據會附 readback_sha256。內外兩個指紋同時存在時必須都相符，兩者皆無時 readback_pinned 為 false。GLB 名單相同不代表動作內容、表情、穿搭及接觸同版，仍依賴可信的三檔雜湊清單。
- 結果為 JSON。退出碼 0 表示指定來源、套件及範圍相符，1 表示不同或證據不足，2 表示指令或版本證據輸入錯誤。unity_verified 與 art_approved 固定為 false。覆蓋以完整 GLB 的全部動作扣除明列 --exclude 計算，沒有隱含排除。

## 重跑

在專案根目錄以 PowerShell 分別執行。三個指令的預期退出碼依序為 1、0、1。--pins 支援檔名對雜湊的 JSON，也支援 delivery-readback.json 的 formats.sha256 及採用收據的 files.after。--evidence 依序接收 BLEND、完整 GLB、LOD1 的獨立紀錄，取各檔 sha 或 output。三者須來自同一次交接。

~~~powershell
$tool = 'tools/acg-character/character_unity_freshness.py'
$s = 'Art/_incoming/su12/chr_protagonist_amemori_sumiha/qa'
$r = 'Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa'
$b = 'Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-sneak-bridge'

python -B $tool --id chr_protagonist_amemori_sumiha --models "$s/m7" --evidence "$s/hair/qa/m7_blend.json" "$s/hair/qa/m7_full.json" "$s/hair/qa/m7_lod.json" --package "$s/f5" --readback-sha256 959672d5489b10c093890dd91fdf94cea4befe24b38e87721704b3fd366b5a5b
python -B $tool --id chr_protagonist_roen --models "$r/r5/models" --pins "$r/r5/models.json" --package "$r/uf/w" --exclude Idle_Art --readback-sha256 531c26458969605450d69d3aac538d81baa626362440d3381f6d1a844fc6207c
python -B $tool --id chr_protagonist_yeh_chengxi --models "$b/pass-copy" --blend "$b/native-pass-copy/chr_protagonist_yeh_chengxi.blend" --evidence "$b/native-pass-saved.json" "$b/pass-copy-full.json" "$b/pass-copy-lod.json" --package Art/_incoming/yeh-unity --readback-sha256 70afc34734dfda27983f00fe0273aa38dd2cdf358e397e95891139bcaad0c427
python -B -m unittest discover -s tools/tests -p "test_character_unity*.py"
~~~

[新測試](../../tools/tests/test_character_unity_freshness.py) 15 項，加既有套件測試共 24 項通過。涵蓋同名來源換版、只變更 LOD1、同大小 FBX 替換、檔案清單及路徑異常、讀回調包、動作時間和排除範圍。

## 葉右袖整合試版 yw3

[模型與時序](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard/fbx-check.json) · [形態核對](../../Art/_incoming/yw3/morph-check.json) · [資產](../../Art/_incoming/yw3/Assets/)

完整 GLB 3840239c9d25 為來源，Blender 重匯主模型 121 骨、6,273 個形態鍵及 163 段骨動畫。時序全部核對，Idle_Art 延至 F1。逐段另核對形態鍵，38 段有需要寫出的曲線，共 23,961 條、1,092,100 個鍵值。其餘段落無需輸出的權重，未憑空新增。開包有 505 條，包含右袖。獨立核對將曲線轉回 GLB 權重，雙向比較來源與輸出的鍵時，誤差小於 0.0001。未驗 Unity 實際匯入、編譯、材質、控制器或動畫播放。

```powershell
$a = "Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/elbow-guard"
python -B tools/acg-character/character_unity_freshness.py --id chr_protagonist_yeh_chengxi --models "$a" --evidence "$a/verify.json" "$a/full.json" "$a/lod.json" --timeline "$a/character-check.json" --package Art/_incoming/yw3 --readback-sha256 f72fa4abcbb5b0c6a613f09395aeb8c8757894298759b7a1bf7ab8d5fceae3e8
```

### 共用形態曲線匯出

新 Generic 包可用 [character_unity_morph.py](../../tools/acg-character/character_unity_morph.py) 加上 --source 完整 GLB 路徑及 --package 套件路徑。可重複 --clip 指定動作，省略則處理全部。只對新檔寫入，已有檔不覆蓋。此版 yw3 已附曲線。工具核對套件、主模型、動作和 GLB 雜湊，以 Blender 重匯的形態鍵順序與實際名稱對應。yw3 另用同版 shape-names.json，後續匯出將名稱與頂點數寫入回讀收據。未解析的映射、變動的非線性曲線和超出動作範圍的變動軌均停止，避免錯配。

將 [Editor 工具](../../tools/acg-character/unity/Editor/) 放入專案 Assets 下的 Editor 目錄。yw3 已含兩個工具，已有共用副本時只保留一份。先選主模型的 .unity.json，執行 Assets/ACG/Import selected character package。再選所需 .morph.json，執行 Assets/ACG/Import selected character morph animation。預期在同目錄另建 .anim，保留骨曲線並加上線性 blendShape 曲線。每個角色每段獨立匯入。既有 .anim 或 .meta、名稱衝突及 FBX 雜湊差異均拒絕寫入。只涵蓋單套穿搭的形態曲線。

## 歷史試版 · 葉整合 yw2

[核對報告](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/fbx-check.json) · [資產](../../Art/_incoming/yw2/Assets/) · [試版範圍](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/lid-split/README.md)

完整 GLB 41cf85c39797 為匯出來源。主模型 121 骨，163 段時序核對一致，含延展的 Idle_Art。僅含單套穿搭與 Generic 骨架動作。BLEND 原生外底補償、獨立取消配對、動態換裝、臉部形態動畫與物理解算不在此包。未驗 Unity。

```powershell
$a = "Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic"
python -B tools/acg-character/character_unity_freshness.py --id chr_protagonist_yeh_chengxi --models "$a/lid-split" --blend "$a/bag-merge/chr_protagonist_yeh_chengxi.blend" --evidence "$a/bag-merge/verify.json" "$a/lid-split/full.json" "$a/lid-split/lod.json" --timeline "$a/lid-split/character-check.json" --package Art/_incoming/yw2 --readback-sha256 d6c6901281c35b28069c905b22169c34211fd3800e9af2b3a8dd29c6c21dc3fc
```

## 歷史試版 · 葉雙轉場 yw1

[本輪試版](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/README.md)以完整 GLB 0492405b0a8e 匯出 [yw1](../../Art/_incoming/yw1/receipt.json)，包含主模型與全部 163 段動畫，含展示片 Idle_Art。[同版檢查](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/fbx-check.json)確認無多檔、漏檔或來源錯配。此包尚未包含後續開包和蹲滾試修，換版時重新比對。匯出啟動時尚未自動記錄回讀指紋，故另綁下列基準。

```powershell
$a = "Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic"
python -B tools/acg-character/character_unity_freshness.py --id chr_protagonist_yeh_chengxi --models "$a/paired" --blend "$a/paired-native/chr_protagonist_yeh_chengxi.blend" --evidence "$a/paired-native/verify.json" "$a/paired/full.json" "$a/paired/lod.json" --package Art/_incoming/yw1 --timeline "$a/paired/check-final.json" --readback-sha256 730bac3822c4366287be47065fddd960fc5ee7d48abc98c3eea3a69728c694ee
```

[幀範圍複驗](../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-basic/paired/fbx-time.json)以 --timeline 讀取同一完整 GLB 的 character_profile check 報告，比較每段 FPS 與輸出起訖。162 個動作均一致。Idle_Art 原為 F0 定格，依匯出器規則延至 F1。此項只適用於以完整 GLB 為來源的套件。
