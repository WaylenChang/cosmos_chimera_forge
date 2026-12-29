"""Validate the roll support studies on all nine independent arm-skin pairs."""

from motion676_candidate import skin, inject, require, ART
from hashlib import sha256
import numpy as np
import json
from motion666_roll import cases

OUT = ART / "motion682"
SOURCE = ART / "motion677"


def test(k):
    path = SOURCE / (k + ".npz")
    trial = dict(np.load(path))
    p = trial.pop("hip")

    def adjust(q, t):
        require(np.allclose(t, trial["time"], atol=1e-7), k + " grid")
        q["Hips", "translation"] = p
        inject(trial, q, t)

    record = skin.solve(k, 120, adjust)
    record.update(source=sha256(path.read_bytes()).hexdigest())
    (OUT / (k + ".json")).write_text(json.dumps(record, indent=2))
    print(k, record["hits"], flush=True)
    require(not record["hits"], k + " contact")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    skin.setup()
    for k in cases:
        test(k)
