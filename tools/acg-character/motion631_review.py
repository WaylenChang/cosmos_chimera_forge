"""Reuse the 620 measurement definitions on the isolated 631 candidate.

No 620 transforms or audit results are loaded. Each diagnostic reads only
631 tracks and the same 428 bind and 620 observation ledger.
"""

import json
from hashlib import sha256
from sys import argv
import motion631_body as trial
import motion620_verify as verify
import motion620_feet as feet
import motion620_clearance as clearance
import motion620_events as events
import motion620_check as check


def run(task):
    for module in (verify, feet, clearance, events, check):
        module.OUT = trial.OUT
        module.CLIPS = trial.CLIPS
        module.KEY = trial.KEY
    if task in ("audit", "views"):
        getattr(verify, task)(trial.REAP, *verify.setup(trial.REAP))
    elif task == "events":
        source = trial.BASE / "motion620/landmarks.json"
        data = json.loads(source.read_bytes())
        summary = dict(
            source="../motion620/landmarks.json",
            sha256=sha256(source.read_bytes()).hexdigest(),
            catalog={trial.REAP: data["catalog"][trial.REAP]},
        )
        (trial.OUT.parent / "landmarks.json").write_text(
            json.dumps(summary, indent=2), encoding="utf8"
        )
        events.inspect()
    elif task == "quick":
        feet.run()
        clearance.run()
    elif task == "check":
        check.run()
    else:
        raise ValueError(task)


if __name__ == "__main__":
    run(argv[1])
