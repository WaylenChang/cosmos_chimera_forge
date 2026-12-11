# 葉澄汐｜第二階段交接（2026-12-12）

驗收已暫停。等使用者要求續作，再使用 blender-anime-character 與 blender-game-motion-extended。先讀[本輪進度](progress.md)及下列 QA 主表。舊版 18／100 是 12 月 3 日的評分紀錄。

## 接手位置

- 已採用版本為 `20261211-yeh-stage-two`。在專案根目錄執行下方指令，核對三檔後開啟[角色檢視器](http://localhost:8687/character-skill-demo.html?character=chr_protagonist_yeh_chengxi)。選取同名本機版本，完整及 LOD1 各應載入 163 段動畫。
- [Drive 角色根目錄](https://drive.google.com/drive/folders/1mmDSViwuaz8Kc2781MktCfFs32Rc1b6o)有三個採用檔及「目前採用版本.json」。若需還原，將根目錄模型複製到下方 candidate，完整 GLB 檔名去掉 `_03b_blender`，其餘兩檔同名。從[第二梯次驗收資料](https://drive.google.com/drive/folders/1Z1d2XXRJvptwMnAOFm7lURZKGEmv0kcH)下載「第二階段驗收證據.zip」，保留結構解壓至 qa，另取同層清理清單。直接開啟「第二梯次_擴充動作驗收.md」，舊捷徑仍標 149 項。
- 首尾姿勢對照使用[第一梯次基準](https://drive.google.com/drive/folders/1mkojAghEevH9LG2cUzzl786cBQwsKZi5)的 candidate。這台電腦的專用量測腳本在 `Art/_incoming/20261211-yeh-full-motion/chr_protagonist_yeh_chengxi/qa/stage-two`，屬本機工作資料。110 個中間模型已清除，舊腳本若讀取試版需改用現行候選重新量測，避免直接重跑舊採用腳本。

```powershell
$role = 'Art/_incoming/20261211-yeh-stage-two/chr_protagonist_yeh_chengxi'
$receipt = Get-Content -Raw "$role/qa/手冊開合定稿試配三格式採用.json" -Encoding utf8 | ConvertFrom-Json
foreach ($file in $receipt.files.PSObject.Properties) {
    $hash = Get-FileHash -LiteralPath "$role/candidate/$($file.Name)" -ErrorAction Stop
    if ($hash.Hash -ne $file.Value.after) { throw $file.Name }
}
# 已有 8687 服務時直接開啟檢視器
./start_local.ps1 -Port 8687 -NoBrowser
```

## 續作順序

依驗收表查未完成的全動作首尾還原、穿戴與接觸、功能事件。先核對手冊正式遊戲道具是否已可取得，若仍缺則記為待驗，接著逐列補查其他缺證項目。逐項追蹤連續無改善輪數，三輪無改善即跳過並保留缺陷。撫摸宙獸五項及從包包取物一項維持暫緩。

整體項目完成後，依台北時間的最後修改日重掃「驗收完成後清理_截至1208盤點.json」列出的三個本機葉工作區，清除 2026-12-09 零時以前的檔案。盤點時有 7 檔，須以執行當時結果為準。

---

# 葉澄汐｜暫停交接（2026-12-03）

本輪在 `roll-transition-game-fit` 收尾。正式驗收通過 18／100（18%），82 項未收項。630 個適用評分格有 96 格達標、1 格低於門檻、533 格缺證。五個基本動作和五動作 GIF 已通過。跑步接待機、跑步接跳躍的混合支撐仍有缺陷。完整通過項目可由下列檢查列出。[逐項進度](progress.md) · [Google Drive 交接備份](https://drive.google.com/drive/folders/1nqouoFtQVoPexs9OEqd5iEi7WgOA-PI7)

## 接手與還原

1. 在 Drive 根目錄讀取 `revision.txt`，用全新專案 checkout 切到該 Git 版本。下載整個交接資料夾並保留目錄結構。Git 提供驗收工具、SKILL、展示台與展示用驗收表。Drive 的「最新模型」提供 BLEND、完整 GLB、LOD1 GLB 及核准的正面與多視圖，「驗收」提供兩份用途不同的卡及進度快照。
2. 安裝 Python 3.11 或更新版。從專案根目錄執行下列 PowerShell 指令，把第一行改成下載位置。還原工具逐份核對 SHA-256；預設還原接手所需資料。若要重現已清理的舊試修，可在全新 checkout 加上 `--include-history`。保留 `manifest.json` 及 `data` 全部分卷。
3. 以 QA 目錄內的現行工作卡與同層角色修正紀錄接棒。先跑收尾檢查，再查看分組覆蓋、缺陷和停止條件。

```powershell
$backup = 'G:\我的雲端硬碟\project\cosmos_chimera_forge backup\characters\chr_protagonist_yeh_chengxi\20261203_葉_18pct_暫停交接'
python "$backup/restore.py" .
$q = 'Art/_incoming/20261202-yeh-fit/chr_protagonist_yeh_chengxi/qa'
$card = "$q/roll-transition-game-fit/local-review.json"
python "$q/verify-round-close.py"
python tools/acg-character/quality_gate.py progress $card
```

## 下一個尚未收項的缺陷

`motion.transition / run-exit-support`。既有六幀混合證據顯示靴底低於地面約 33–39 mm。翻滾接待機已整合。接手後先讀現行卡與 `roll-transition-game-fit/transition-audit`。該目錄保留原支撐摘要、完整 GLB 的相位搜尋、兩個候選時點及原生 BLEND 測值。試驗選了跑步第 10 幀接待機、第 8 幀接跳躍，均混合六幀；仍缺兩個 GLB 在相同設定下的完整回讀與遊戲景別判讀。恢復修模前依 SKILL 執行 `pre-repair`，沿用已驗過的片段證據。服裝與髮型依分組逐件核對覆蓋，僅補缺證或明顯異常的部位。

最新三輪為 `roll-transition-game-fit`、`roll-transition-native`、`run-hair-loop-02`。Drive 清單的 `archive` 欄逐檔記錄已輪替的舊模型路徑與 SHA-256，可依需要還原。

## 收尾實測

已從備份在獨立目錄還原 6,330 個路徑，核對 5,880 份不同內容的 SHA-256。工作卡與展示用卡都重現 18／100 及相同的 630 格評分分布，修正紀錄可讀。37 個資料分卷均已核對 Google Drive 伺服器的 SHA-256。本機已清理 9 個早期輪次共 23 個模型檔（4,198,354,904 位元組），清理後現行卡仍通過相同的 18 項。
