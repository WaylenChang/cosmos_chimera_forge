# 生活器物部件產生器（cosmos_chimera ADR-0016、P1-19b）

依「功能 × 時代 × 部件槽 × 變體」用 Blender 產生低面數部件，交付到遊戲 repo 的 `Assets/_Project/Art/Objects/`。規格見遊戲 repo `docs/design/everyday-objects.md`；功能目錄見 `everyday-objects-catalog.md`。

```
blender -b --factory-startup --python tools/object-kit/build.py -- [--functions Hoe,Barrel] [--eras Primal,Future] [--no-export] [--render <dir>]
```
- 輸出：每個功能一個 `<Family>/<Function>/<Function>.fbx`，內含 8 個時代的 `<Era>_<slot>_v<k>`（k = 0–5）各一個物件與每槽一個毀損版 `<Era>_<slot>_dmg`，全部在同一個功能座標系（Z 向上、正面 -Y，原點在握把或落地點）。遊戲端每槽取一個變體放在同一原點即可組裝。一檔含全部時代，所以匯出時不能用 `--eras` 只建部分時代（只預覽請加 `--no-export`）。
- 輕量交付（`GENERATOR_VERSION` 3）：manifest `hashes` 記每檔的幾何雜湊（名稱、材質、拓撲、法線、COLOR_0）；雜湊沒變的檔案不重寫，重建只動到真的改了的檔（不重傳 LFS、Unity 不重匯入）。檔數 4,200 → 525。
- 變體排序（Q-A44，`GENERATOR_VERSION` 2）：每槽依 `kit_lib.SLOT_AXIS` 的軸由小到大排成 v0–v5：結構槽 `round` 依填滿率（體積 ÷ 外框體積，鼓起的較圓），飾件槽 `ornate` 依表面積 ÷ 外框表面積（浮雕、溝紋較多）。`SLOT_AXIS` 須與遊戲 `ObjectCatalog.SlotAxis` 一致；遊戲依 `Roundness`／`Ornament` 偏向對應區段抽變體。
- 毀損版（Q-A43）：取排序居中的變體，在離上下兩端各 15 % 以外的高度帶內把一側壓平到傾斜的缺口面（邊緣漸弱，不切斷、不加面），再加幾處淺凹痕；缺口面的頂點毀損遮罩 B = 1。三角形數與原變體相同，`max_assembled` 也把它算進每槽最大值。遊戲端在 `Damage ≥ 0.5` 時整件改用毀損版，並可能整個不畫末端槽（`ObjectCatalog.EndSlot`）。
- 四星球形體（Q-A38，`everyday-objects.md#四星球形體`）：`kit_forms.regional(name, region)` 註冊的形體另外輸出 `<Function>_<Region>.fbx`（`Ocean`／`Gale`／`Radiant`／`Metropolis`），manifest 記在 `functions.<F>.regions.<Region>.<Era>`；`--regions none` 只建共用版、`--skip-shared` 只建地區版（共用版 rng key 不含地區，加地區不會改到已交付的共用 FBX）。預覽圖為 `objects-<Function>-<Region>.png`。地區工藝（材質角色）見 `kit_lib.REGION_STYLE`，須與遊戲 `ObjectMeshes.RegionCraft` 一致。105 個功能的四星球形體全部到齊（Q-A38 第 4 批完成）。
- `object-kit.json`：部件槽、各變體三角形數、毀損版三角形數 `tris_dmg`、`max_assembled`（每槽取最大者相加）、`distinct`（每槽有幾個不同的變體）。任一組合超出預算（手持 600、擺設 1500、機械 4000）時，建置失敗。
- `--render`：每個功能一張 `objects-<Function>.png`，8 個時代 × 3 列（前兩列隨機組合、第三列毀損版），用卡通預覽材質。
- 遊戲端門檻：`Bootstrap/Tests/EditMode/ObjectKitImportTests`。

## 結構
| 檔案 | 內容 |
|---|---|
| `kit_lib.py` | 幾何基本形（box、cyl、lathe、ring、tube、plate）；各時代工藝語彙 `STYLE`（倒角、表面雜訊、材質角色）；時代綁帶 `band`（繩、鐵箍、黃銅、螺栓、鉚釘、發光縫、鐵絲、符文）；收尾 `finish` |
| `kit_forms.py` | 每個功能的 8 個時代等價形體 |
| `forms_<組>.py` | 其他功能組的形體（家具、燈具、工具、容器、機械、載具 `forms_vehicle`、塑像 `forms_figure`、樂器與學術 `forms_instrument`…）；`build.py` 自動匯入，用 `kit_forms.function` 註冊。載具的原點在車體中央下方的地面（船在水線、飛行器在吊艙下方地面），行進方向 +X、側面朝 -Y；役畜與轎夫不在部件內 |
| `forms_region_<批>.py` | 四星球形體：先導批 `forms_region_pilot.py`（9 個功能）、柄具 `forms_region_hafted.py`（8 個手工具，沿用先導的地區柄／接合／柄尾）；桿具 `forms_region_rods.py`（釣竿、紡錘、筆刷、手杖、笛、號角；機構依時代分三層，形體依地區）；家具 `forms_region_furniture.py`（7 個功能，沿用共用版各時代的檯面高度：海洋靈屋與角形鞍頂、疾風雕凳與泥柱祭壇、日耀圓頂亭與蓮座、鋼鐵依時代）；3C 殼體器 `forms_region_device.py`（8 個功能；3C 發光規則：只有蒸汽龐克、未來、廢土、遠古畫發光件；機構依時代分三層，外殼依地區：海洋鞍頂柚木盒、算盤、棒圖、竹梆、皮影幕；疾風葫蘆圓殼、播棋計數板、說話鼓、彩繪皮幕；日耀黃銅圓筒與圓頂、珠算盤、星盤、廟鐘架、kavad 神龕盒；鋼鐵依時代）；工坊機械 `forms_region_machine.py`（7 個功能，沿用共用版各時代佔地；動力依時代分層：手工時代人力與火、工業馬達、蒸汽鍋爐、廢土拼裝、未來線圈核心、遠古符文柱，頂上加地區冠飾：海洋背帶織機、雙竹筒活塞風箱、舂米長槽、鞍頂窯棚、長灶與炒鍋、竹管冷凝蒸餾；疾風窄條織機與拖石、陶缽風箱、多窩磨石台、插樁陶窯、圓灶三腳鍋、葫蘆蒸餾；日耀坑織機、手搖風扇鍛爐、蓮座砧、chakki 手磨、圓頂煙囪磚窯、U 形灶與平鍋、degh-bhapka 蒸餾；鋼鐵依時代）；軟件 `forms_region_soft.py`（7 個功能，沿用共用版各時代尺寸：海洋竹浮網、露兜編袋、藤背簍、藤球、月亮風箏、貝珠、竹竿長幡；疾風葫蘆浮網、珠串皮袋、流蘇皮背包、彩繪菱形風箏、方旗錐頂竿；日耀撒網、紅帶麻袋、布包袱與銅壺、patang 風箏、菩提念珠、三角旗圓頂竿；鋼鐵依時代）；文件 `forms_region_document.py`（7 個功能；記錄類不發光，只有遠古符文槽用發光材質：海洋貝葉經、棒圖海圖、竹筒信、鞍頂角公告板；疾風皮囊書、錐蓋卷筒、珠算板、彩繪皮圖、泥柱公告；日耀布包經書、紅帳本、圓布圖、紅線信封、圓頂亭公告；鋼鐵依時代）；容器 `forms_region_vessel.py`（13 個功能，沿用共用版尺寸：海洋竹桶、藤編、炒鍋與 tudung 罩、tumpeng 托盤；疾風葫蘆、盤編籃、三腳鍋、塔吉鍋、長嘴茶壺；日耀黃銅 lota 與 handi、ghanta 鈴、thali；鋼鐵依時代）；樂器與學術殼體器 `forms_region_instrument.py`（8 個功能，沿用共用版尺寸；機構依時代分三層：手工羊腸弦、獸皮、卵石、敲擊條，機械鋼弦、螺栓、鏈、錶盤、搖柄，高科技光弦與浮空件：海洋 sape 船形琵琶、kendang 臥鼓、甘美朗鍵琴配竹管共鳴、angklung、congkak 船形棋盤、椰殼秤盤竹秤、竹片遮光鏡；疾風 kora 大葫蘆豎琴、djembe 杯鼓配樁環、balafon 葫蘆共鳴木琴、mbira、oware 台座棋盤、葫蘆秤盤叉柱秤、皮製縫隙眼罩；日耀雙葫蘆 sitar、tabla 一對、jal tarang 水碗／簧風琴、shruti 箱、chaupar 十字布棋盤、圓頂黃銅天平、長柄眼鏡；鋼鐵依時代）；塑像 `forms_region_figure.py`（4 個功能；機構依時代分三層：手工風車槳、拉線、雕刻與布，機械發條鑰匙、齒輪、鉚釘，高科技光眼與光環：海洋竹竿藤編風動人偶、紗籠娃娃配角形頭飾、鞍頂神龕下的柚木柱像、長橢圓角尖面具；疾風凳座拉線人偶、長頸串珠娃娃、階梯泥台與樑頭樁的高瘦像、長臉鋸齒面具配樁冠；日耀圓頂架懸絲傀儡、花瓣裙圓頂冠娃娃、蓮座坐像與光環、圓臉圓頂冠花瓣面具；鋼鐵依時代）；其餘機械 `forms_region_works.py`（7 個功能，沿用共用版各時代佔地，風泵與吊車仍是 P3-17 路邊 3–5 m 野外機械；手工時代靠手腳、獸力、水與火，機械與高科技時代在同一框架旁放 `forms_region_machine.engine`：海洋雙滾筒甘蔗榨機、竹管水車、竹人字架藤滑車、蠟染銅章台與染鍋、竹下射水輪、草蓆縫架、泵鑽，蟹螯帆竹塔；疾風叉柱槓桿榨與陶鍋配重、桔槔、叉柱吊桿、葫蘆章印地布、樁環陶火塘、皮繩縫架、弓鑽，陶塔插樁；日耀 kolhu 臼榨、波斯水車陶罐鏈與圓頂齒輪房、圓頂滑車木龍門、木版印花台、圓頂獸力磨、刺繡框、珠鑽，圓頂磚塔；鋼鐵依時代）；載具 `forms_region_vehicle.py`（8 個功能，沿用共用版各時代尺寸與原點；手工時代保留 +X 端的車轅、軛或抬桿供 P3-17 接役畜，機械時代鐵輪或輪胎加引擎，高科技時代浮墊：海洋鞍頂角罩竹車、上翹竹橇、蟹螯帆舷外浮杆獨木舟、竹條礦車、蟹螯帆風車、竹筏上的大風箏、竹獨輪車、鞍頂竹轎；疾風圓編籃車與實心輪、皮製沙橇配樁欄、彩繪平底舟、編籃礦車、皮帆風車、葫蘆形熱氣球、編籃獨輪車、皮吊椅轎；日耀圓頂罩與彎軛牛車、圓頂篷橇、圓頂艙屋船、黃銅箍礦車、神輿戰車、圓頂燈籠氣球、黃銅獨輪車、圓頂 doli；鋼鐵依時代）；燈具 `forms_region_lamp.py`（6 個功能；光源槽一律發光：手工時代火焰、機械時代火焰或燈泡、高科技時代的光）；地區招牌語彙 `lash`／`horn`（海洋）、`pegs`／`zig`（疾風）、`dome`／`petals`（日耀）、`fins`／`steps`（鋼鐵）；殼體器依時代分三層機構（手工／機械／高科技） |
| `build.py` | 建置、預算檢查、FBX 匯出、manifest、預覽圖 |

## 規則
- **可重現**：亂數一律用 `rng_for(...)`（key 字串的 crc32），不用 Python 的 `hash()`。
- **共用尺寸**：會被其他部件槽依賴的尺寸（桶高、半徑、握柄長度），一律用 `F(p, …)` 從（功能、時代）的 frame 亂數流抽取。各槽的 `J(p, …)` 只用在局部細節。若在接合尺寸上用了 `J`，蓋子會浮在桶身上方。
- **變體**：每槽 6 個，來源有兩個：局部抖動，以及 `morph` 的剖面調制（沿部件自身高度鼓起或收腰，兩端固定，接合面不動）。
- **材質**：物件材質命名為 `m_<名稱>`（如 `m_wood`、`m_brass`、`m_glow_rune`），遊戲端依名稱與地區配色重新上色。預覽色票 `PALETTE` 只用於預覽圖。
- **頂點色 COLOR_0**（線性值）：R 凹處（壓暗）、G 凸邊（磨損提亮）、B 毀損遮罩（遊戲端依 `Damage` 設門檻）、A 1。
- **新增功能**：在 `kit_forms.py` 用 `@function(name, family, slots, size)` 註冊。`name` 必須是遊戲 `ObjectFunction` 的成員，部件槽數必須等於 `ObjectCatalog.SlotCount`，否則門檻測試會失敗。
