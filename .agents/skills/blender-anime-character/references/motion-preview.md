# 四格動作 GIF 預覽

在專案根目錄執行。需要 Blender 4.4 以上與安裝 Pillow 10.1 以上的 Python。工具會找 `BLENDER`、PATH 或 Windows 的標準安裝位置，可用 `--blender` 指定執行檔。

```powershell
python tools/acg-character/character_motion_gif.py "<最終角色.glb>" --clips <本次實際片段ID列表> --output "Art/_incoming/<task-id>/<角色ID>/qa/<角色ID>_motion.gif"
```

優先使用含動畫的最終 GLB，只有 .blend 或動畫只保存在 .blend 時可直接傳入該檔。來源使用單一角色及指定套裝的場景。相機預設從角色正面（Blender 的 −Y）偏轉 25°，朝向不同時用 `--yaw` 調整。

`--clips` 後逐一填入候選檔中的完整片段名稱，以空格分隔。基本任務按主技能順序只選本次適用的基本片段，擴充任務只選受委託的片段。逐一確認片段功能，缺項登記在檢查表。工具依清單順序每四段一組並排播放，最後一組只顯示剩餘片段。

開啟 GIF 檢查四格的全身取景、實際片段標籤、各組切換與循環。附上 GIF 連結，列出實際片段與缺項或無法產出的原因。若來源 .blend 依賴 NLA 混合、條帶變速或自訂腳本，優先使用已烘焙的 GLB。

## 多角色同動作比較

需要比較步態、姿態幅度或表演差異時，用各角色最終遊戲檔做成同畫面並排的循環 GIF。每欄固定一位角色，每次播放同一種動作；標出角色與實際功能，例如同一輪中標清「攻擊」與「進攻號令」。採相同視角、可比的全身景別與來源播放速度，每段同時起播，較短的片段可停在末幀等其他角色播完。從既有四格預覽重組時，依每位角色各片段的實際幀數找切點。重開成品核對段落切換、幀延時與循環；要判讀肩肘或裝備間隙時，另附具體問題幀的正側面修前／修後對照。

## 互動式 2D／3D 展示

在專案根目錄執行 `./start_local.ps1`，由成果審查台名冊工具列開啟「Blender 角色建模展示」。從掛載的 Drive 工具包根目錄執行同一支啟動腳本也能開啟展示與讀取掛載版本。直接指定角色可用 `/character-skill-demo.html?character=<角色ID>`。角色與版本各有選單。同角色可切換本機候選、封存、掛載 Drive、已連結的 Drive 套件、交接備份或手動匯入。刷新圖示會重掃清單並重讀選定版本。

- 角色使用名冊或 Drive 的完整 `chr_...` ID。新候選使用 `Art/_incoming/<task-id>/<角色ID>/candidate/<角色ID>.glb`。任務與封存版本 ID 使用小寫英數、連字號或底線，以英數開頭。LOD、QA 暫存與檔名不符的模型會略過。
- 同一任務的現行候選維持固定路徑。覆寫前可執行 `python tools/character_candidates.py archive --task <task-id> --character <角色ID> --version <版本ID>`，封存到 `qa/versions/<版本ID>/<角色ID>.glb`，展示清單以任務和封存版本識別。版本 ID 在同一角色與任務下只能使用一次。`python tools/character_candidates.py list` 可讀取同一清單。
- Drive 掛載沿用 `characters/<角色ID>/<角色ID>_03b_blender.glb`。瀏覽器連結 Drive 時，使用合規的角色 ID 與套件 ID。交接備份從專案角色的備份清單列出名稱合規的完整候選，讀取時先驗證 SHA-256。既有本機舊版命名依掃描器的相容路徑讀取。手動匯入完整模型用 `<角色ID>.glb`，匯入版本由檔案修改時間與大小識別。
- 將正面圖與多視圖命名為 `<角色ID>_front.png`、`<角色ID>_turnaround.png`，可和 GLB 一起匯入。候選可取同角色 Drive 圖片補缺。主立繪、未標明視圖與單獨的側背面圖一律略過。

在 3D 區拖曳旋轉、滾輪縮放、雙擊回到預設鏡頭。在 2D 區用滾輪縮放，放大後拖曳平移，雙擊重設。各版本保存鏡頭、視圖、圖面位置、部位、著裝、衣件款式和動作。分欄比例與收合狀態全頁共用。選擇及手動匯入的檔案保存在同一瀏覽器的網站資料，清除網站資料後會回到預設。

預設四格同時播放跑步、翻滾、跳躍與蹲下起立。可切換單一片段、待機、運鏡、身體特寫或衣件，並從片段選單選取 GLB 內的實際動作。GLB 若有拆件，可在網格節點附 glTF extras 的 reviewLayer（body、clothes 或 hair）供展示切換。衣件可用 reviewGarment 選擇 crown、tunic、stole、arms、girdle、skirt、trousers、sandals 或 censer 對應的圖示。驗收時使用選定版本的實際 GLB，並把版本及發現寫回檢查表。
