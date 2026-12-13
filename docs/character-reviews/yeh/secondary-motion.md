# 葉澄汐服裝、髮型與飾品物理複核

**先修跑步捲袖，再補移動動作漏掉的髮束與掛杯動態。** 目前同一件配件在不同片段會從明顯擺動變成完全跟隨身體。全局加大擺幅會放大原有動作的問題。這輪只讀採用版 20261211-yeh-stage-two，沒有更動模型。

## 直接量測

核對採用收據三個 SHA-256 後，用 Blender 5.2.2 LTS 重開[原生場景](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/native.json)，讀取 [Action 四元數](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/curves.json)，逐一核對[完整 GLB](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/full.json) 與 [LOD1](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/lod.json)。163 段排除展示定格後有 162 段。[逐段表](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/clips.csv)空白表示該原生骨沒有完整四元數曲線。原生半幀取樣，匯出取鍵值，與片段首姿的局部角差超過 0.01° 計作有活動。此數值僅用來排除浮點噪聲。

| 追蹤部件 | 代表骨 | 三格式各自有活動的段數 |
|---|---|---:|
| 主髮束 | Swing_HairLock1 | 41 / 162 |
| 馬尾 | Swing_TiedHair | 41 / 162 |
| 外層髮束 | LeafOuter1 | 13 / 162 |
| 蝴蝶結飄帶 | Swing_Bow_tail | 40 / 162 |
| 杯繩與杯身 | Swing_CupHanger、Swing_CupPivot | 各 41 / 162 |

三格式的上述活動 ID 集合逐骨相同，故本輪優先回查來源動作及烘焙清單。121 段沒有查到 Swing 或 Leaf 系列局部旋轉活動。靜態片段可有意固定，不能把 121 直接當故障數。

另用兩精度、兩穿搭、16 段動作，按 60 Hz 讀變形後可見模型的網格座標。髮件轉回頭骨空間，杯身轉回上胸骨空間，計算相對首樣本的最大頂點距離。下表為完整原款，單位 mm。[完整結果](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/relative-full.json) · [LOD1](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/relative-lod.json)

| 動作 | 馬尾 | 外層髮束 1 | 飄帶 | 杯身 |
|---|---:|---:|---:|---:|
| 跑步 | 66.55 | 130.41 | 86.73 | 134.75 |
| 基本跳 | 47.17 | 79.18 | 90.98 | 87.80 |
| 向前跳、向後跳、蹲跳 | <0.001 | <0.001 | <0.001 | <0.001 |
| 騎乘跑、滑翔、游泳移動、攀爬移動、拋竿 | <0.001 | <0.001 | <0.001 | <0.001 |
| 倒地 | 28.02 | <0.001 | 11.58 | 73.30 |

低於 0.001 mm 的列已查兩款與兩套裝。表內為局部最大行程，無法單獨判斷是否自然、受力或可見。頭部本身有動作，例如蹲跳相對首樣本移動約 365 mm。杯身主要繼承上層擺骨，不能只查 BP_Carry 子骨。髮針和腿包等硬件固定跟隨載體可合理保留。

## 修正順序與驗收

1. **兩側捲袖**　[服裝分層與拉伸對照](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/clothes.md)查到跑步左 F9–10、右 F19–21 的局部邊長異常。原裝左側一邊中位 6.10 mm，F10 達 43.79 mm。同姿勢只停用該件形態補正後約為中位的 1.04 倍。先核形態鍵疊加、權重以及左右袖口接縫，保留其餘驅動。修後同幀對照邊長、翻面、手臂接觸與全身輪廓。兩套及兩精度都要看，尚未判定可見穿模。
2. **髮束與掛杯**　先以基本跳對照前後跳及蹲跳，逐段補根端固定、慣性落後、落地回擺與收斂。外束要和主束分相位，瀏海守住額頭與眼睛。杯繩保長度、杯體維持剛性，查杯口是否擦到包體或手臂。游泳另驗阻力與浮力，滑翔查相對風，不能套同一乾髮參數。已查[飄帶對頭帽](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/next-hair/README.md) 40,672 組零交會，範圍不含肩背、髮束互碰或切換。
3. **服裝求解**　內搭已有質點彈簧 Cloth、固定上縫、碰撞及行程限制，讀回時快取未烘焙，自碰撞關閉。飄帶有 XPBD 節點，領巾、外衣下擺另做貼合。先做從起幀連算、開關求解器對照和循環預熱，再決定是否局部增加自碰撞。兩 GLB 的袖摺、腰擺、褲腳共五根輔骨未見直接有效蒙皮權重，單改其旋轉無法直接帶動網格。先確認是否經驅動器轉形態鍵，再選擇有效輸出。
4. **收項**　以同一來源重匯雙 GLB，逐段核對實際網格、根部漂移、自由端位移和循環速度。按 [BOTW-1](../../../.agents/skills/blender-anime-character/references/motion-art.md) 全身原速連看，另在缺陷視角回看問題幀。這輪沒有重算全套連續布料、實測引擎即時物理或取得全段目視，原判保留。

重現時先用 Blender 背景禁用自動腳本執行 [native.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/native.py) 及 [actions.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/actions.py)，再用 Python 依序執行 [scan.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/scan.py)、[relative.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/relative.py)、[report.py](../../../Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi/qa/botw-physics/report.py)。本機 QA 依賴原任務目錄。
