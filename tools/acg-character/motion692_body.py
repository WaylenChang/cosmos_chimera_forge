"""Original 428 two-hand lob. Reuse the project bind solver and static weapon, not an action."""

import json
from hashlib import sha256
from unittest.mock import patch
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
import motion603_body as bind
import motion603_events as events
from motion692_evidence import CLIP, ROOT, export
from motion429_hands import SRC, MODEL, BASE, check
from human_deformation import read

OUT = ROOT / "body"
# Input to the two-link solver in actor space.
# Shoulder offset xyz, bearing, elevation, bank, chest yaw, lean, hips yzx, gaze, clavicle.
# Shared neutral is only a calibration boundary for blending. The action has fresh anchors.
# fmt: off
PLAN={
0:bind.REST,
4:[.013,-.006,.094,8,2,-6,-27,8,.805,-.009,-.012,1,0],
8:[.016,-.012,.096,4,3,-7,-30,12,.784,.008,-.019,2,-1],
10:[.014,-.007,.092,3,7,-6,-28,11,.779,.017,-.008,-1,1],
14:[.010,.006,.090,1,18,-3,-25,7,.791,.024,.008,-6,4],
17:[.009,.009,.085,0,23,-2,-24,5,.798,.018,.015,-9,6],
18:[.009,.009,.085,0,23,-2,-24,5,.798,.018,.015,-9,6],
20:[.007,.011,.084,-1,29,1,-26,2,.794,-.001,.007,-10,8],
22:[.005,.012,.090,-2,33,2,-28,-2,.782,-.020,-.006,-11,9],
25:[.012,.005,.091,-1,30,-1,-27,0,.786,-.018,-.011,-9,7],
28:[.016,.001,.092,2,19,-4,-24,4,.795,-.006,-.015,-5,4],
32:[.012,.002,.089,6,8,-5,-22,6,.814,.001,-.011,-1,2],
35:bind.REST}
# fmt: on
def controls(clip):
    check(clip == CLIP, "Scope")
    rows = export()
    phase = {r["phase"]: r["design_key"] for r in rows if r["source"] == "grenade"}
    check(
        [phase[n] for n in ("brace", "flash", "lift", "high")] == [17, 18, 21, 22],
        "Observed phases",
    )
    # Ease endpoints into the equipment stance.
    return PchipInterpolator([-1, *PLAN, 36], [PLAN[0], *PLAN.values(), PLAN[35]])(
        np.arange(141) / 4
    )


def main():
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "428")
    game = json.loads((BASE / "motion603/landmarks.json").read_bytes())["catalog"][
        CLIP
    ]["game"]
    check(
        game["hand"] == "both"
        and game["frames"] == 36
        and not game["root_motion"]
        and not game["loop"],
        "Game contract",
    )
    check(game["events"] == [dict(name="ev_spawn_fx", frame=18, time_ms=600)], "FX")
    (a,) = [a for a in doc["animations"] if a["name"] == CLIP]
    check(
        all(
            np.allclose(arr(s["input"]).ravel(), np.arange(36) / 30)
            for s in a["samplers"]
        ),
        "Timing",
    )
    with patch.multiple(bind, OUT=OUT, CLIPS=[CLIP], study=controls):
        bind.solve(doc, arr)
    q = dict(np.load(OUT / f"{CLIP}_141.npz"))
    report = events.inspect(CLIP, q, game)
    (OUT / "events.json").write_text(json.dumps({CLIP: report}, indent=1))
    print({k: v for k, v in report["attack"].items() if k != "points_m"})


def mount(script):
    key = "const props609="
    prefix, tail = script.split(key, 1)
    source, post = tail.split(";", 1)
    pack = json.loads(source)
    q = dict(np.load(OUT / f"{CLIP}_141.npz"))
    tr = pack["tracks"][CLIP]
    check(tr["held"] == "heavy" and len(tr["pose"]) == len(q["time"]), "609")
    tr["pose"] = np.column_stack(
        [q["origin"], R.from_matrix(q["rotation"]).as_quat()]
    ).tolist()
    return prefix + key + json.dumps(pack, separators=(",", ":")) + ";" + post


if __name__ == "__main__":
    main()
