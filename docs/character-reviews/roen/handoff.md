# 洛恩本機驗收交接

2026-12-07 收尾時，外套前襟試作以 a6bb055 的本機門檻複核。98 個副項中，發布後讀回占 1 項。本機正式通過 **1／97（1.03%）**，通過項為設定圖對位（9／10）。其餘 96 項缺證，其中 4 項同時待修。596 個適用評分格中 18 格達標、2 格低於門檻、576 格待補。

兩套造型各五動作、205 幀的三格式量測已保留。接棒從翻滾時空身腰胯的自交回歸開始，再處理外套胸腹、腰頭材質歸屬與掛牌固定端及替換款配色。正常速度全身景別的翻滾依新版判準複驗。

## 在原工作區接棒

本機備份位於 `/workspace/roen-backups/2026-12-07/`，含 `roen-handoff.tar`、`SHA256SUMS` 和 `接棒說明.md`。在該目錄執行下列指令，解開後從主驗收卡讀取進度。正式門檻尚有缺項時，進度與檢查命令均會回傳 1。

```sh
sha256sum -c SHA256SUMS
restore_dir=$(mktemp -d)
tar -xf roen-handoff.tar -C "$restore_dir"
cd "$restore_dir"
qa=Art/_incoming/roen-wrist-review/chr_protagonist_roen/qa
python3 tools/acg-character/quality_gate.py progress "$qa/洛恩前襟收尾驗收.json"
```

備份 SHA-256 為 `081f9e4f34b2a182518a997a9c3aadd2e44bfafcd7e0f360df6c9c178c317eaa`。最新 BLEND、完整 GLB 及 LOD1 位於 `$qa/洛恩新版物理解算/外套下襬避開掛牌/`。展示台仍使用「雙吊飾碰撞與色樣整合」基準。若使用另一台機器，需另取得本機備份；Git 僅提供工具與交接入口。
