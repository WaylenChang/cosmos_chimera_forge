# 葉澄汐本機驗收進度

2026-12-03，指南針候選（`compass-rose-fit`）。驗收卡 SHA-256 為 `b3d3f424ee332b7a61c7276d78cc0a265c2a2f6a4276814800153d669d4de8e7`。

| 狀態 | 副項 | 說明 |
| --- | ---: | --- |
| 正式通過 | 3／100 | 來源與基準、交付組可獨立載入、展示入口。 |
| 本輪新增結案 | 未計 | 本次進度指令未提供同範圍前卡。 |
| 已驗待整合 | 1 | 蹲起兩套造型的完整 GLB 與 LOD 均已讀回第 0–48 幀，接續整合及回歸。 |
| 確認待修 | 2 | 指南針吊飾、吊杯。吊杯與右袖口外壁交會共 7 幀。 |
| 缺證 | 97 | 尚有維度或缺失欄待審，包括部分待修與待整合副項。 |
| 已跳過 | 0 | 共用調整紀錄涵蓋 2 個副項。 |

在保有本機證據的工作區，從專案根目錄執行下列命令可讀取最新狀態。

```sh
python tools/acg-character/quality_gate.py progress Art/_incoming/20261202-yeh-fit/chr_protagonist_yeh_chengxi/qa/compass-rose-fit/local-review.json
```
