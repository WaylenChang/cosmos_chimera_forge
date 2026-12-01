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

從成果審查台名冊工具列開啟「Blender 角色建模展示」，或啟動本機審查台後開啟 [character-skill-demo.html](../../../../character-skill-demo.html)。版本選單同時列出本機 Art/_incoming 任務內 candidate/ 的完整角色 GLB，以及成果審查台中 Drive 已通過或暫時採用的 GLB。直接開展示頁時，用雲朵圖示連結成果審查台。選取角色的另一版本時會保留來源皆支援的部位、動作與鏡位。Agent 更新本機檔案後，可用重新讀取圖示更新清單及畫面。

本機預設展示阿爾俊。候選目錄的 2D 圖片優先，同角色的 Drive 參考圖可補足缺項。右上角資料夾圖示可手動選取 GLB 和 2D 圖片，圖片檔名中的 hero／portrait、front、side、back、turnaround 用於配對視圖。

預設四格同時播放跑步、翻滾、跳躍與蹲下起立。可切換單一片段、待機、運鏡、身體特寫或衣件。GLB 若有拆件，可在網格節點附 glTF extras 的 reviewLayer（body、clothes 或 hair）供展示切換。衣件可用 reviewGarment 選擇 crown、tunic、stole、arms、girdle、skirt、trousers、sandals 或 censer 對應的圖示。片段與網格分層取自實際 GLB，缺項以停用圖示或格內訊息標示。
