"""Reuse the same debugging browser and the existing live recorder."""

import os
import subprocess
import sys

import motion814_probe as probe
from motion815_stage import once
from motion816_stage import HOME, TAG, read


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = once(script, "811|812[a-z]?", "815f|816[a-z]?")
    script = once(script, "home,'motion812',tag", "home,'motion816',tag")
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in ("GAIT812", "SHOTS812", "TRACE812", "PARITY812", "CONTROL816", "WIDE816")
    }
    tag = TAG
    preset = name
    if name in ("control", "shots", "wide"):
        if name == "wide":
            script = once(script, "width:1160,height:820", "width:1560,height:820")
            env["WIDE816"] = "1"
        if name == "control":
            env["CONTROL816"] = "1"
            tag = "815f"
        script = once(
            script,
            "  if(preset)await ev",
            "  return await require('./motion816_views.cjs')({ev,send,save,out});\n  if(preset)await ev",
        )
        preset = ""
    elif name == "walk":
        preset = ""
    root = HOME / tag
    before = set(root.glob("check-*"))
    subprocess.run(
        ["node", "-e", script, "816", tag, preset, "726"],
        check=True,
        env=env,
        cwd=probe.HERE,
        timeout=210,
    )
    (folder,) = set(root.glob("check-*")) - before
    assert not read(folder / "errors.json")
    return folder


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(run(name))
