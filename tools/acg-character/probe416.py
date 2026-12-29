"""Short diagnostics only. Advance every tick and skip stateless observations."""

import json
import os
import subprocess
import sys
import time

import cloth326
import stage416
from focus411 import catalog

PLAN = {
    "chr_pet_s": [0, 3, 4, 8, 19, 25, 34, 53, 54, 56, 60],
    "chr_getup": [1, 5, 8, 15, 19],
    "chr_climb_move": [8, 15, 24, 25],
    "chr_mine_pick": [11, 12, 13],
    "chr_atk_axe_1h_dash": [6, 24, 26],
}


def run(selected):
    plan = {k: v for k, v in PLAN.items() if not selected or k[4:] in selected}
    return evaluate(plan, stage416, True)


def evaluate(plan, room, short):
    assert plan
    ids = [next(i for i, (_, n, _) in enumerate(catalog) if n == name) for name in plan]
    code = cloth326.program(room.PORT, ids)
    for old, new in [
        (
            'await send("Page.addScriptToEvaluateOnNewDocument"',
            'await send("Page.enable");await send("Page.addScriptToEvaluateOnNewDocument"',
        ),
        (
            "window.fitFrame(v,t);",
            "v.defer96=true;try{window.fitFrame(v,t)}finally{v.defer96=false}if(v.draw96){v.draw96.draw();v.draw96=null}",
        ),
        (
            "const panels=v.fabric26.parts.filter",
            "if(!("
            + json.dumps(plan).replace('"', r"\"")
            + ")[c.name].includes(Math.round(t*30)))continue;const panels=v.fabric26.parts.filter",
        ),
        (
            "sheet.sample(rows.length,times.length-1);",
            "sheet.sample(Math.round(t*30),times.length-1);",
        ),
        ("  delete clip.sheet;", "  delete clip.sheet;if(failure)throw failure;"),
    ]:
        if not short and old.startswith(("const panels=", "sheet.sample(")):
            continue
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    folder = room.ROOM / (("diag" if short else "control416_") + str(time.time_ns()))
    env = dict(
        os.environ, OUT=folder.name, ROOM_CDP_PORT="19383", BASE155="0", CONTINUOUS="1"
    )
    for k in ("DENSE", "SLEEVE", "CYCLE", "FAST"):
        env.pop(k, None)
    start = time.monotonic()
    subprocess.run(
        ["node", "-", "detail"],
        cwd=room.ROOM,
        input=code.encode(),
        env=env,
        check=True,
        timeout=210,
    )
    if not short:
        print(folder, round(time.monotonic() - start, 1), "s", flush=True)
        return folder
    for a in json.loads((folder / "result.json").read_bytes()):
        print(
            a["name"],
            "frame arm thigh flags sleeveWidth sleevePath areaMin areaMax skirtLong skirtShort skirtWidth",
        )
        for r in a["rows"]:
            q = r["pieces"].values()
            print(
                round(r["t"] * 30),
                sum(map(len, r["hits"])),
                sum(len(h) for k, h in r["thighs"]),
                sum(v[4] + v[5] for v in q),
                *(
                    round(v, 1)
                    for v in [
                        max(x[1] for x in r["strain"]),
                        max(x[1] for x in r["panels"]),
                        min(x[2] for x in r["strain"]),
                        max(x[2] for x in r["strain"]),
                        max(x[9] for x in q),
                        max(x[10] for x in q),
                        r["extension"]["Over skirt"],
                    ]
                ),
            )
    print(folder, round(time.monotonic() - start, 1), "s", flush=True)


def control():
    from audit416 import paths, read

    refs = {}
    for room in (stage416.source, stage416):
        room.check(live=True)
        folder = evaluate({"chr_walk": None}, room, False)
        clips = read(folder, "result")
        assert read(folder, "catalog") == catalog and read(folder, "served")[
            "studio.js"
        ] == room.release.digest(room.ROOM / "studio.js")
        assert len(clips) == 1 and clips[0]["name"] == "chr_walk"
        result = paths(clips, folder, refs)
        (folder / "summary416.json").write_text(json.dumps(result, indent=1))
        refs[clips[0]["name"]] = clips[0]


if __name__ == "__main__":
    if sys.argv[1:] == ["--control"]:
        control()
    else:
        run(sys.argv[1:])
