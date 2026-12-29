"""Replay the exact mounted movement/defense presets at 1x, in one browser."""

from motion823_stage import STAGE, TAG, OUT, HOME, verify, patch, read, base
import motion814_probe as probe
import motion816_review as review
import sys
import os
import json
import subprocess


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = base.base.src.once(script, "811|812[a-z]?", "823[a-z]?")
    script = base.base.src.once(script, "home,'motion812',tag", "home,'motion823',tag")
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("GAIT812", "SHOTS812", "TRACE812", "PARITY812")
    }
    before = set(OUT.glob("check-*"))
    subprocess.run(
        ["node", "-e", script, "823", TAG, name, "726"],
        cwd=probe.HERE,
        check=True,
        timeout=210,
        env=env,
    )
    (folder,) = set(OUT.glob("check-*")) - before
    assert not read(folder / "errors.json")
    return folder


if __name__ == "__main__":
    batch = os.environ.get("BATCH823", "live")
    dest = OUT / batch
    mon = review.monitor
    mon.OUT, mon.LOG, mon.__file__ = (
        dest,
        dest / "review.log",
        str(__import__("pathlib").Path(__file__).resolve()),
    )
    with patch.multiple(
        review,
        STAGE=STAGE,
        TAG=TAG,
        OUT=OUT,
        HOME=HOME,
        batch=batch,
        dest=dest,
        verify=verify,
        run=run,
    ):
        if "--worker" in sys.argv:
            review.worker()
        else:
            assert sys.argv[1:]
            dest.mkdir(exist_ok=False)
            os.environ["TASK816"] = json.dumps(sys.argv[1:])
            try:
                mon.watch()
            except BaseException:
                mon.alert()
                raise
