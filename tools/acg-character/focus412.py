"""Run full-step, mounted cloth checks with current-tick fit receipts."""

import json
import os
import subprocess
import sys
import time

import cloth326
from focus411 import PRIORITY, analyze, available, catalog
from measure328 import read
from stage412 import PORT, ROOM, check, release


def validate_fit(row):
    release.require(
        row["prepared412"] == row["accepted412"] + row["retry412"] == 1, "Missing or repeated fit"
    )
    release.require(
        row["pushes412"] >= 0 and row["retry412"] == int(row["pushes412"] > 0) and row["earlyMs412"] > 0,
        "Pressure validation missing",
    )


def run(names, *, room=ROOM, port=PORT, transfer=False):
    available()
    ids = [next(i for i, (_, n, _) in enumerate(catalog) if n == key) for key in names]
    code = cloth326.program(port, ids)

    def change(old, new):
        nonlocal code
        release.require(code.count(old) == 1, old)
        code = code.replace(old, new)

    change(
        'await send("Page.addScriptToEvaluateOnNewDocument"',
        'await send("Page.enable");await send("Page.addScriptToEvaluateOnNewDocument"',
    )
    change(
        "window.fitFrame(v,t);",
        """const prev412={...window.fitStats412};
    const before412=window.waistStats351?.sharedRows412||0;
    v.defer96=true;try{window.fitFrame(v,t)}finally{v.defer96=false}
    if(v.draw96){v.draw96.draw();v.draw96=null}
    const staged412=window.fitStats412;
    const fit412=Object.fromEntries(Object.keys(staged412).map(k=>[k,staged412[k]-(prev412[k]||0)]));
    fit412.shared=window.waistStats351.sharedRows412-before412;""".replace("\n", " "),
    )
    change("rows.push({t,fitMs,hits", "rows.push({t,fitMs,fit412,hits")
    change("  delete clip.sheet;", "  delete clip.sheet;clip.gpu={};if(failure)throw failure;")
    if transfer:
        change("const prev412=", "const old413={...window.transfer413};const prev412=")
        change("fit412.shared=window.waistStats351.sharedRows412-before412;",
               "fit412.shared=window.waistStats351.sharedRows412-before412;"
               "for(const k in old413)fit412[k]=window.transfer413[k]-old413[k];")
    folder = room / (f"focus{room.name[4:]}_" + str(time.time_ns()))
    if transfer and os.environ.get("AMEMORI_JOB"):
        from pathlib import Path
        from watch407 import write
        write(Path(os.environ["AMEMORI_JOB"]), "active.txt", folder.name)
    env = dict(os.environ, OUT=folder.name, ROOM_CDP_PORT="19383", BASE155="0", CONTINUOUS="1")
    for key in ("DENSE", "SLEEVE", "CYCLE", "FAST"):
        env.pop(key, None)
    print("Replay", folder, flush=True)
    start = time.monotonic()
    subprocess.run(
        ["node", "-", "detail"], cwd=room, input=code.encode(), env=env, check=True, timeout=455
    )
    # The original comparator's 405 branch checks every CPU contact and both walls.
    review = analyze(folder, ids, 405, time.monotonic() - start)
    for record, clip in zip(review["actions"], read(folder, "result"), strict=True):
        record.pop("gpu")
        samples = [r["fit412"] for r in clip["rows"]]
        record["fit"] = {k: sum(s[k] for s in samples) for k in samples[0]}
        for s in samples:
            validate_fit(s)
            release.require(s["shared"] > 0, "Missing current waist frame sharing")
        print(record["name"], record["fit"], flush=True)
    (folder / "review.json").write_text(json.dumps(review, indent=2), encoding="utf8")
    return review


if __name__ == "__main__":
    check()
    print(run(PRIORITY[1:] if "--rest" in sys.argv else PRIORITY[:1]))
