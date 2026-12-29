"""Keep the same 812F gate and browser profile. Store every run in a separate receipt."""

import os
import subprocess
import sys
from pathlib import Path
from motion813_stage import TAG, HOME, OUT, once, digest, read
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
CHECK = HERE / "motion812_check.cjs"


def run(test, tag=TAG, steps=726, trace=False):
    assert digest(CHECK).startswith("49f06e47")
    script = CHECK.read_text("utf8")
    script = once(script, "811|812[a-z]?", "812f|813[a-z]?")
    script = once(script, "home,'motion812',tag", "home,'motion813',tag")
    script = once(
        script,
        "raw:rows812,lanes:live415",
        "raw:rows812,alarms:playback96.stats.sleeper813,overlap:playback96.stats.overlap813,lanes:live415",
    )
    target = HOME / tag
    target.mkdir(parents=True, exist_ok=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ["SHOTS812", "GAIT812", "PARITY812", "TRACE812"]
    }
    if trace:
        env["TRACE812"] = "1"
    preset = ""
    if test.startswith("parity"):
        env["GAIT812"] = test.split(":", 1)[1] if ":" in test else "walk"
        env["PARITY812"] = "1"
    elif test in ("switch", "guard"):
        env["SHOTS812"] = test
    elif test.startswith("audit:"):
        script = once(
            script,
            "  if(preset)await ev",
            """  return await require('./motion813_views.cjs')({ev,send,save,delay,out});
  if(preset)await ev""",
        )
        env["MODE813"] = test[6:]
    elif test != "walk":
        preset = test
    before = set(target.glob("check-*"))
    subprocess.run(
        ["node", "-e", script, "813", tag, preset, str(steps)],
        check=True,
        env=env,
        cwd=HERE,
        timeout=220,
    )
    (folder,) = set(target.glob("check-*")) - before
    assert read(folder / "errors.json") == []
    return folder


def parity(folder):
    import motion812_compare as prev

    with patch.multiple(prev, HOME=HOME.parent, OUT=OUT):
        prev.compare(
            "motion812/812f/check-1798378020503", "motion813/" + TAG + "/" + folder.name
        )


if __name__ == "__main__":
    test = sys.argv[1]
    f = run(
        test,
        steps=int(sys.argv[2]) if len(sys.argv) > 2 else 726,
        trace="--trace" in sys.argv,
    )
    if test == "parity":
        parity(f)
