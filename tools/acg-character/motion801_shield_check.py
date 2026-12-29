"""Review 801 single-arm motion on the complete uncovered 800 skin, including prop mounts."""

from motion801_shield import OUT, SRC, load, rig, read, digest, fk, write
import audit
import runpy
import sys
from unittest.mock import patch
import numpy as np


def contacts(rows):
    target = "chr_atk_axe_1h_roll"
    group = [r["clip"] for r in rows if r["clip"] != target]
    for step, keys in [("32", group), ("8", [target])]:
        with (
            patch.multiple(rig, OUT=OUT, SRC=SRC, load=load),
            patch.multiple(audit, OUT=OUT, SRC=SRC, load=load),
            patch.object(sys, "argv", ["audit.py", step, *keys]),
        ):
            runpy.run_path(
                str(rig.ART / "motion794/shield/audit.py"), run_name="__main__"
            )
    result = {}
    for r in rows:
        s = read(OUT / (r["clip"] + ".sample.json"))
        assert s["source"] == r["source"] and r["event"] * 4 in s["frames120"]
        result[r["clip"]] = {
            key: s[key]
            for key in (
                "source",
                "samples",
                "body",
                "weapon",
                "pair",
                "digits",
                "digit_intersection_frames120",
            )
        }
    assert sum(x["samples"] for x in result.values()) == 269
    return result


def verify():
    rows = read(OUT / "trial.json")
    assert len(rows) == len({r["clip"] for r in rows}) == 24
    d, a = load()
    results = {}
    for r in rows:
        f = OUT / r["file"]
        assert digest(f) == r["source"]
        with np.load(f) as raw:
            q = dict(raw)
        assert np.allclose(q["time"], np.arange(4 * r["frames"] + 1) / 120)
        m, _ = fk(d, a, q)
        error = 0.0
        for side, prefix in [("Right", ""), ("Left", "left_")]:
            world = m[side + "Hand"] @ q[prefix + "mount"]
            error = max(
                error,
                abs(world[:, :3, 3] - q[prefix + "origin"]).max(),
                abs(world[:, :3, :3] - q[prefix + "rotation"]).max(),
            )
        assert error < 1e-7
        i = 4 * r["event"]
        hold = 16 if r["clip"].endswith("_spin") else 12
        stop = abs(m["RightHand"][i : i + hold + 1] - m["RightHand"][i]).max()
        assert stop < 1e-6
        if r.get("mode"):
            base = OUT.parent / "base" / r["file"]
            assert digest(base) == r["carrier"]
            with np.load(base) as data:
                for b in q:
                    if b in ("Root", "Hips", "hip") or b.endswith(
                        ("Leg", "Foot", "Toes")
                    ):
                        assert np.array_equal(q[b], data[b]), (r["clip"], b)
        results[r["clip"]] = dict(
            source=r["source"],
            samples=len(q["time"]),
            mount=error,
            hold=stop,
            stats=read(f.with_suffix(".metrics.json")),
        )
    write(OUT / "verified.json", results)
    print(
        "Verified",
        len(results),
        sum(r["samples"] for r in results.values()),
        flush=True,
    )
    if "--contacts" in sys.argv:
        write(OUT / "contacts.json", contacts(rows))


if __name__ == "__main__":
    verify()
