"""Check a continuous 35-pose walk against archived live rooms."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import stage421 as stage
import trace420 as trace


def walk(folder=None):
    with patch.object(trace.check419, "PLAN", [["walk", 34]]):
        out = folder or trace.capture(stage)
    sources = [
        (414, "動態參考", stage.stage414.ROOM / "match1798222469455249300"),
        (420, "調整前", stage.base.ROOM / "match1798222458517456800"),
        (stage.VERSION, "垂袖與裙擺", out),
    ]
    data = []
    for version, label, d in sources:
        rows = trace.read(d, "result")["snapshots"]
        assert trace.read(d, "served")["studio.js"] == stage.release.digest(d.parent / "studio.js")
        assert trace.read(d, "mount") == trace.read(out, "mount")
        assert [r["j"] for r in rows] == list(range(35))
        keys = [[r[k] for k in ("clip", "j", "phase", "bones", "clock")] for r in rows]
        if version == 414:
            ref = keys
        assert keys == ref
        for j in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, 34):
            assert (d / f"chr_walk-{j}.png").stat().st_size > 1000
        stats = trace.metrics(rows)
        print(d.name, stats)
        data.append([str(version), label, f"../{d.parent.name}/{d.name}",
                     {"walk": [stats["tip"][1], stats["swing"][1]]}])
        if d == out:
            # A downward binding on both sides through the whole walk,
            # including the swing reversals and return to entry.
            (d / "walk.json").write_text(json.dumps(stats, indent=2))
            assert stats["drop"][0] > 190 and stats["lip"][0] > 40
            assert stats["free"][-1] < 24 and stats["reverse"] == 0
    template = Path(__file__).with_name("compare420.html").read_text("utf8")
    a, b = template.index("<option"), template.index("</select>")
    template = template[:a] + '<option value="walk">走路</option>' + template[b:]
    template = template.replace("DATA420", json.dumps(data, ensure_ascii=False))
    template = template.replace("19232/", f"{stage.PORT}/").replace("開啟 420", f"開啟 {stage.VERSION}")
    template = template.replace("(name==='getup'?33:30)", "34").replace("首輪", "35 個姿勢")
    (out.parent / "walk.html").write_text(template, "utf8")
    return out


if __name__ == "__main__":
    stage.check()
    walk(stage.ROOM / sys.argv[1] if len(sys.argv)>1 else None)
