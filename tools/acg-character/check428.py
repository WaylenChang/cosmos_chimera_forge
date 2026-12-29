"""Audit contacts at the same poses as the shoulder captures."""

import sys
from unittest.mock import patch
import verify427
import trace427 as t
import stage428
import replay427

if __name__ == "__main__":
    stage = t.stage427
    if "428" in sys.argv:
        stage = stage428
    t.FREE = [["walk", 8], ["run", 8]]
    if "full" in sys.argv:
        t.FREE = [["walk", 34], ["run", 34], ["climb_move", 34], ["craft_forge", 24]]
    t.SAMPLE = t.SAMPLE.replace(
        "0,20,36,44,51,52,54,56,2337+56",
        "0,1,2,3,4,5,6,7,8,9,10,12,14,16,18,20,24,30,36,52,56,2337+5",
    )
    t.VIEWS = (
        replay427.VIEWS.replace("v.bones.get('Hips')", "v.bones.get('LeftUpperArm')")
        .replace("focus.y+=.16", "focus.y-=.044")
        .replace("w=.55", "w=.175")
        .replace("-1.15,-.11,3", "2.6,.08,2")
        .replace(
            "location.port==='19238'?'426':'427'", "location.port==='19239'?'427':'428'"
        )
        .replace("name==='run'?'跑步':'走路'", "name+'   '+j")
    )
    if "mount" in sys.argv:
        import mount427

        with patch.object(mount427, "stage427", stage):
            mount427.capture()
        sys.exit(0)
    with patch.object(verify427, "stage427", stage):
        folder = verify427.run(False)
    for row in t.read(folder, "result")["snapshots"]:
        if any(row["hits"]):
            print(row["clip"], row["j"], list(map(len, row["hits"])))
