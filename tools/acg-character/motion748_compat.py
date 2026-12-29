"""Read-only branch audit. No room creation or patching."""

from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import numpy as np
import motion605_stage as legacy
from motion530_stage import checked
from motion430_stage import require
from motion748_props import PISTOL, REVOLVER, KEYS, geometry
from motion748_body import OUT


def select(clip, requested=None):
    """Use the firearm only on an explicit variant or the new dedicated ID."""
    if clip in KEYS and (
        requested == KEYS[clip] or (clip == REVOLVER and requested is None)
    ):
        return 748, KEYS[clip]
    if clip in legacy.LENGTHS and requested in (None, legacy.config(clip, None)[0]):
        return 605, legacy.config(clip, None)[0]
    raise KeyError((clip, requested))


def main():
    source = OUT.parent / "motion630/667/weapons/game-adapter.json"
    clips = {c["clip"]: c for c in json.loads(source.read_bytes())["clips"]}
    require(
        PISTOL == legacy.WAND and REVOLVER not in clips and len(legacy.LENGTHS) == 5,
        "lookup",
    )
    report = {
        "adapter": sha256(source.read_bytes()).hexdigest(),
        "legacy": {},
        "explicit": {},
    }
    for k, n in legacy.LENGTHS.items():
        c = clips[k]
        study, weapon = select(k)
        require(
            c["study"] == study and weapon == ("wand" if k == PISTOL else "dagger"), k
        )
        require(
            {b["mode"] for b in c["branches"]} == {"dual_wield", "one_hand_shield"}, k
        )
        require(
            all(
                b["frames"] == n
                and b["hand"] == ("both" if k == legacy.BLOCK else "right")
                and b["events"]
                == (
                    "ev_spawn_fx@11"
                    if k == PISTOL
                    else "ev_hit@" + str(legacy.EVENT[k])
                    if k in legacy.EVENT
                    else ""
                )
                and not b["root_motion"]
                for b in c["branches"]
            ),
            k,
        )
        report["legacy"][k] = dict(
            study=study,
            weapon=weapon,
            frames=n,
            key=legacy.EVENT.get(k),
            branches=c["branches"],
        )
    require(set(geometry()) == set(KEYS.values()), "mesh names")
    audit = json.loads((OUT / "audit.json").read_bytes())
    with TemporaryDirectory(dir=OUT) as tmp:
        for k, w in KEYS.items():
            require(select(k, w) == (748, w), k)
            checked(OUT / "body", tmp, k, 24)
            file = OUT / "body" / f"{k}_93.npz"
            require(sha256(file.read_bytes()).hexdigest() == audit[k]["sha"], k)
            with np.load(file) as a:
                require(
                    "left_mount" not in a
                    and int(a["spawn_frame"]) == legacy.EVENT[PISTOL] == 11,
                    k,
                )
                require(np.allclose(a["impact"], a["muzzle"][44]), k)
                require(
                    np.allclose(
                        a["muzzle"],
                        a["origin"] + a["rotation"] @ a["muzzle_local"],
                        atol=1e-6,
                    ),
                    k,
                )
                require(np.allclose(a["aim"], a["rotation"][:, :, 2], atol=1e-6), k)
                report["explicit"][k] = dict(
                    weapon=w,
                    study=748,
                    keys=[24, 93],
                    socket="RightHand",
                    local=a["muzzle_local"].tolist(),
                    axis="+Z",
                    mount=a["mount"].T.ravel().tolist(),
                    ev_spawn_fx=11,
                    sha=audit[k]["sha"],
                )
    (OUT / "compat.json").write_text(json.dumps(report, indent=2))
    print("605 default routes and both alternatives verified")


if __name__ == "__main__":
    main()
