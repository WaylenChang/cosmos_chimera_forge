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
