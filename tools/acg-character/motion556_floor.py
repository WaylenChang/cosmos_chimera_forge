"""Review the inherited field cast against the fitted floor with no prop replacement."""

import json
import re
import motion548_stage as parent
from motion480_floor import TEST
from motion429_preview import capture
from motion429_rig import require

OUT = parent.OUT.with_name("motion556") / "sole"
KEY = "chr_field_deploy"


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "0,8,16,20,23,26,28,30,32,35,38,42,45,n-1",
        )
        .replace(
            "frames.push({clock,",
            TEST.replace("boot|shoe", "Lug sole|boot|shoe").replace(
                "frames.push({floor480,clock,",
                "frames.push({floor480,held:v.studioProp?.name||null,clock,",
            ),
        )
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[1.1,.3,3],[3,.04,.32],[2.35,.32,1.76],[-2,.13,.8]",
        )
        .replace("side?.156:1.22", "side?.215:1.17")
    )


def run(OUT, parent, menu):
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
    dest = OUT / "views" / (KEY + ".json")
    if not dest.exists():
        capture(
            KEY,
            root=OUT,
            stage=parent.STAGE,
            manifest=parent.META,
            transform=detail,
            menu=menu,
        )
    rows = json.loads(dest.read_bytes())["frames"]
    out = []
    for i, f in enumerate(rows):
        low = {
            k: round(v[1] * 1000, 3)
            for k, v in f["floor480"].items()
            if re.search("Lug sole", k, re.I)
        }
        require(low, "no foot geometry")
        out.append(dict(frame=i, sole_mm=min(low.values()), held=f["held"]))
    print(
        len(out),
        min(x["sole_mm"] for x in out),
        max(x["sole_mm"] for x in out),
        out[30:33],
    )
    (OUT / "sole.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    run(OUT, parent, True)
