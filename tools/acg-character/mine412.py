"""Compare identical mining inputs on separate mounted players, with and without deferred work."""

import os
import subprocess
import sys
import time

import cloth326
import perf405
from measure328 import read
from stage412 import ROOM, PORT, release

PLAYERS = {326: (release.DEST, release.PORT), 405: (perf405.room, perf405.port), 412: (ROOM, PORT)}


def run(version, deferred=True, ticks=36):
    room, port = PLAYERS[version]
    code = cloth326.program(port, [103])

    def inject(old, new):
        nonlocal code
        release.require(code.count(old) == 1, old)
        code = code.replace(old, new)

    inject(
        'await send("Page.addScriptToEvaluateOnNewDocument"',
        'await send("Page.enable");await send("Page.addScriptToEvaluateOnNewDocument"',
    )
    body = "window.fitFrame(v,t);"
    if deferred:
        body = "v.defer96=true;try{window.fitFrame(v,t)}finally{v.defer96=false}if(v.draw96){v.draw96.draw();v.draw96=null}"
    inject("window.fitFrame(v,t);", body)
    inject(
        "rows.push({t,fitMs,hits",
        "rows.push({t,fitMs,rig412:[...v.bones.values()].flatMap(b=>b.matrixWorld.toArray()),hits",
    )
    inject("  delete clip.sheet;", "  delete clip.sheet;if(failure)throw failure;")
    if ticks < 36:
        inject("for(const t of times){", "for(const t of times.slice(0," + str(ticks) + ")){")
    dest = room / ("mine412_" + ("deferred_" if deferred else "direct_") + str(time.time_ns()))
    env = dict(os.environ, OUT=dest.name, ROOM_CDP_PORT="19383", BASE155="0", CONTINUOUS="1")
    for key in ("DENSE", "SLEEVE", "CYCLE", "FAST"):
        env.pop(key, None)
    print(version, dest, flush=True)
    start = time.monotonic()
    subprocess.run(
        ["node", "-", "detail"], cwd=room, env=env, input=code.encode(), timeout=390, check=True
    )
    print("Elapsed", time.monotonic() - start, "s", flush=True)
    clip = read(dest, "result")[0]
    release.require(clip["name"] == "chr_mine_pick" and len(clip["rows"]) == ticks, "Incomplete history")
    return dest


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        version, route, count = arg.split("-")
        run(int(version), route == "defer", int(count))
