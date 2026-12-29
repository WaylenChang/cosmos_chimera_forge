"""Confirm 531 whirl, complement with the visible release window and verify 428."""

import json
from hashlib import sha256
import numpy as np
from motion590_prop import h, SRC, read

OUT = h.BASE / "motion624"
CLIP = "chr_atk_sling_whirl"
# Manual screen XY in the 201 x 142 review crop, corresponding to the leftmost 450 x 318 pixels.
# fmt: off
marks={
3860:("aim",(64,64),(44,91),(43,114),(101,109),None,None),
3862:("rotate",(64,64),(44,91),(45,116),(104,119),None,None),
3868:("rotate",(64,64),(44,91),(44,110),(101,112),None,None),
3870:("rotate",(65,63),(44,91),(44,111),(101,110),None,(130,100)),
3872:("rotate",(65,63),(44,91),(44,115),(105,114),None,(95,66)),
3874:("rotate",(65,63),(44,91),(47,116),(107,121),None,(64,61)),
3880:("rotate",(65,63),(44,91),(44,109),(101,108),None,(141,120)),
3894:("aim",(65,63),(44,91),(44,115),(105,115),None,(96,63)),
3896:("last_wind",(65,63),(44,91),(45,117),(105,116),None,None),
3898:("start_throw",(63,63),(44,91),(48,119),(102,130),None,None),
3900:("arm_low",(54,64),(38,91),(69,120),(120,135),None,None),
3902:("forward",(50,62),(42,94),(64,86),(98,80),(92,112),None),
3904:("high",(50,61),(40,86),(59,64),(77,42),(89,91),None),
3906:("overhead",(52,63),(41,83),(64,46),None,(85,73),None),
3908:("overhead",(56,64),(51,81),(69,45),(61,35),(88,79),None),
3910:("deliver",(69,67),(61,85),(91,76),(102,62),None,None),
3912:("turn",(58,68),(66,86),None,None,None,None),
3914:("follow",(48,67),(58,86),None,None,None,None)
}
# fmt: on
def run():
    (OUT / "body").mkdir(parents=True, exist_ok=True)
    raw, d, a = read(SRC)
    h.check(sha256(raw).hexdigest() == h.MODEL, "428")
    source = json.loads((h.BASE / "motion531/landmarks.json").read_bytes())
    whirl = source["events"][CLIP][0]
    h.check(
        whirl["observations"][0]["points"]["near_wrist"]["xy"] == [222, 86]
        and whirl["observations"][-1]["points"]["near_wrist"]["xy"] == [281, 130],
        "531",
    )
    (anim,) = [s for s in d["animations"] if s["name"] == CLIP]
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    catalog = {
        s["grip_mode"]: r
        for s in spec
        for r in s["clips"]
        if "chr_" + r["action_id"] == CLIP
    }
    h.check(
        all(
            a(s["input"]).size == 30
            and np.allclose(a(s["input"]).ravel(), np.arange(30) / 30, atol=1e-6)
            for s in anim["samplers"]
        ),
        "30 Hz",
    )
    for r in catalog.values():
        h.check(
            r["frames"] == 30
            and not r["root_motion"]
            and not r["loop"]
            and r["hand"] == "right"
            and r["weapon_type"] == "sling"
            and r["events"] == [dict(name="ev_release", frame=22, time_ms=733)],
            "Contract",
        )
    samples = [
        dict(
            frame=i,
            seconds=i / 30,
            phase=p,
            points={
                k: [round(x[0] * 450 / 201, 1), round(x[1] * 318 / 142, 1)]
                for k, x in zip(
                    "head right_shoulder right_elbow right_wrist left_wrist likely_pouch".split(),
                    pts,
                    strict=True,
                )
                if x
            },
        )
        for i, (p, *pts) in marks.items()
    ]
    data = dict(
        actor=h.MODEL,
        catalog=catalog,
        whirl_531=whirl,
        release=dict(
            url="https://www.youtube.com/watch?v=jBe1SdjDxDc&t=128s",
            title="A Plague Tale Requiem Aim Sling Prime Shot Defend King Hugo Kingdom",
            method="Manual projected XY, x right, y down. Public silent track <=360p sampled from 3860/30 at 30 Hz and scaled to 566 x 318. Times nominal. Approximate visibility, allow 20px and 36px in motion blur.",
            view="Behind and to right. Target is a small practice boat at the yellow marker on the river, approx [282,157]. Camera zooms during delivery. Hand rises, goes above head, then swings across. The marker remains visible towards the right of the head. No reliable fingers, leg support, cord separation time or free stone track. Ends before next take.",
            observations=samples,
        ),
    )
    (OUT / "landmarks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8"
    )


if __name__ == "__main__":
    run()
