"""Link verified screenshots by step. The still viewer does not drive the player."""

import json
from pathlib import Path
import sys
import stage420 as stage
from measure328 import read
from check419 import PLAN
from trace420 import metrics


def build(folder):
    study = stage.ROOM
    assert folder.parent == study
    sources = [
        ("414", "動態參考", stage.stage414.ROOM / "match1798219779164349300"),
        ("419", "調整前", stage.base.ROOM / "match1798219763655950600"),
        ("420", "柔袖與裙擺", folder),
    ]
    reference = read(folder, "result")["snapshots"]
    data = []
    for version, label, path in sources:
        served = read(path, "served")
        assert all(
            stage.release.digest(path.parent / t.replace("-astra_fit", "")) == h
            for t, h in served.items()
        )
        assert read(path, "mount") == read(folder, "mount")
        rows = read(path, "result")["snapshots"]
        for p, q in zip(reference, rows, strict=True):
            assert all(p[k] == q[k] for k in ("clip", "j", "clock", "bones", "phase"))
        values = {}
        for name, step in PLAN:
            clip = [q for q in rows if q["clip"] == "chr_" + name]
            assert [q["j"] for q in clip] == list(range(step + 1))
            for i in (0, 5, 6, 8, 12, 15, 16, 21, 22, 26, step):
                img = path / f"chr_{name}-{i}.png"
                assert img.stat().st_size > 1000
            # Exclude the three subsequent steps of the second cycle.
            summary = metrics(clip[:-3])
            values[name] = [summary["tip"][1], summary["swing"][1]]
        data.append(
            [version, label, "../" + path.parent.name + "/" + path.name, values]
        )
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf8")
    assert template.count("DATA420") == 1
    dest = study / "compare420.html"
    dest.write_text(
        template.replace("DATA420", json.dumps(data, ensure_ascii=False)),
        encoding="utf8",
    )
    print(dest)
    return dest


if __name__ == "__main__":
    build(stage.ROOM / sys.argv[1])
