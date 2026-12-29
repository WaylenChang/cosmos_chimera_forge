"""Frozen 772 sibling for the five pending 428 actions."""

import sys
import json
import numpy as np
import motion772_stage as prev
import motion745_stage as m
from motion430_stage import ENTRY as ENTRY, require

OUT = prev.OUT.with_name("motion785")
STAGE = prev.STAGE.with_name("motion785")
META = STAGE / "785.json"
PORT = 19597
URL = f"http://127.0.0.1:{PORT}"
TITLE = "785 · 雨森 428 動作驗收"
SPEC = {
    "chr_atk_scythe_reap": (781, 133, 627, 17, "雙手大鐮收割"),
    "chr_atk_rocket_launcher_2h_line": (782, 133, 609, 16, "肩扛火箭筒"),
    "chr_atk_melee_sweep": (783, 117, 618, 14, "重錘橫掃"),
    "chr_atk_sword_2h_front": (784, 117, 499, 14, "雙手大劍下斬"),
    "chr_atk_sword_2h_sweep": (784, 133, 499, 16, "雙手大劍橫掃"),
}
SOURCES = {
    k: (n, OUT.parent / f"motion{n}/body/{k}_{count}.npz")
    for k, (n, count, _, _, _) in SPEC.items()
}
CAMERAS = {k: s[2] for k, s in SPEC.items()}


def build(study):
    for k, (n, file) in SOURCES.items():
        q = dict(np.load(file))
        require(
            len(q["time"]) == SPEC[k][1]
            and np.allclose(q["time"], np.arange(len(q["time"])) / 120),
            k + " clock",
        )
        require(
            all(
                np.isfinite(value).all()
                for value in q.values()
                if value.dtype.kind == "f"
            ),
            k + " finite",
        )
        if n == 784:
            log = json.loads((file.parent.parent / (k + "_audit.json")).read_bytes())
            metrics = json.loads((file.parent.parent / (k + ".json")).read_bytes())
            require(
                m.digest(file) == log["sha"] == metrics["body"]
                and log["sampled"] == len(q["time"])
                and not log["weapon"]
                and not log["skin"],
                k + " skin",
            )
            require(
                metrics["edge"] > 0.9
                and metrics["distance"] < 0.012
                and metrics["metrics"]["step_max"] < 10,
                k + " strike",
            )
    m.build(study, prev, prev.TITLE, TITLE, SOURCES, {})
    rows = json.loads((OUT / "trial.json").read_bytes())
    for row in rows:
        k = row["clip"]
        row.update(camera=CAMERAS[k], event=SPEC[k][3], addition=SPEC[k][0] == 782)
    (OUT / "trial.json").write_text(json.dumps(rows, indent=2))


def evidence(row, audit, frames, prop, item):
    k = row["clip"]
    n, path = SOURCES[k]
    require(
        row["source"] == m.digest(path) and audit["tool_delta"] < 1e-5, k + " mount"
    )
    pose = m.matrix(frames, row["held"])
    i = SPEC[k][3]
    prop.update(event_frame_30=i)

    def point(local):
        return pose[:, :3, 3] + pose[:, :3, :3] @ np.asarray(local)

    if n == 782:
        from motion747_prop import MUZZLE

        tip = point(MUZZLE)[i]
        axis = pose[i, :3, 2]
        require(axis[2] > 0.999 and tip[2] > 0.6, k + " launch")
        prop.update(muzzle_at_event=tip.tolist(), aim_at_event=axis.tolist())
        item.update(muzzle=tip.tolist(), aim=axis.tolist())
        return
    if n == 781:
        study = json.loads((OUT.parent / "motion781/metrics.json").read_bytes())
        require(
            study["blade_surface_min_frame_120"] == i * 4
            and study["distance_at_68_mm"] < 1,
            k + " blade",
        )
        prop.update(
            grip_span_mm=420,
            front_to_balance_mm=116.7,
            blade_distance_mm=study["distance_at_68_mm"],
        )
        return
    if n == 783:
        from motion757_prop import mark

        strike = point(mark(k))
        reference = json.loads(
            (OUT.parent / "motion773/weapon-tracks.json").read_bytes()
        )[k]["game_marker_m"]
        prop.update(
            grip_span_mm=490,
            travel_m=0.0,
            motion_space="A step is already present in Hips and returns to its origin. Trigger only once on the event.",
        )
    else:
        from motion499_stage import EVENT

        strike = point([0, 0.76, 0])
        reference = EVENT[k][1]
    travel = 15 * (strike[i + 1] - strike[i - 1])
    dist = float(np.linalg.norm(strike[i] - reference) * 1000)
    require(
        dist < 12 and (travel[1] < -2 if k.endswith("front") else travel[0] > 2),
        k + " marker " + str(dist),
    )
    if n == 784:
        alignment = float(travel @ pose[i, :3, 2] / np.linalg.norm(travel))
        require(alignment > 0.90, k + " leading edge")
        prop.update(edge_dot=alignment)
    prop.update(
        game_marker_m=strike[i].tolist(),
        contact_m=strike[i].tolist(),
        legacy_contact_m=reference,
        marker_delta_mm=dist,
        velocity=travel.tolist(),
    )
    item.update(candidate_hit_marker_m=strike[i].tolist())


def preview(study):
    m.preview(study, SOURCES)
    checks = json.loads((OUT / "audit.json").read_bytes())
    for k, (n, count, tag, i, _) in SPEC.items():
        data = json.loads((OUT / "views" / (k + ".json")).read_bytes())
        require(
            i in data["cols"] and (len(data["frames"]) * 4 + 1) == count,
            k + " event frame",
        )
        require(checks[k]["receipt"] == m.digest(OUT / "views" / (k + ".json")), k)
        print(k, "checked", i, checks[k]["peak_deg"], checks[k]["tool_delta"])


if __name__ == "__main__":
    module = sys.modules[__name__]
    preview(module) if "--preview" in sys.argv else build(module)
