"""Independent checks on digit surfaces and exchange markers."""

import json
import numpy as np
from motion467_body import read, SRC, OUT, CLIPS, GAP, check
from motion434_screen import fk
from motion430_fist import surface, deform, candidates, intersections


def audit():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    stats = {}
    for role, name in enumerate(CLIPS):
        q = dict(np.load(OUT / (name + ".npz")))
        _, delta = fk(doc, arr, q)
        stats[name] = {}
        for side in ["Right", "Left"]:
            faces, labels, groups, x = surface(doc, arr, side)
            rows = {}
            for i in (
                (
                    [0, 93, 118, *range(121, 141), 200]
                    if not role
                    else [0, *range(56, 78), 90, *range(97, 112), 117, 157, 220]
                )
                if side == "Right"
                else [0, 45, 78, 116, 162, 199, 229]
            ):
                p = deform(groups, {k: v[i] for k, v in delta.items()}, len(x))
                pairs = candidates(p, faces)
                hits = intersections(p, faces, labels, pairs)
                rows[i] = hits
                if hits:
                    print(name, side, i, hits, flush=True)
            stats[name][side] = rows
    (OUT / "fingers.json").write_text(json.dumps(stats, indent=2), encoding="utf8")


def report():
    k = json.loads((OUT / "kinematics.json").read_bytes())
    d = json.loads((OUT / "contact.json").read_bytes())
    check(len(d) == 230, "Full check required")
    report = {
        "sampling_hz": 30,
        "keys": 230,
        "actors": {},
        "owner_change_key": 118,
        "support_overlap_keys": [111, 123],
        "axes": "Metres. Y up and local +Z forward. Compose actor transforms before comparing the cup pose.",
        "rigid_prop": "motion462_prop.geometry()['cup']",
        "metadata": "origin is the bottom center of the cup. Rotation is row-major. Use one mesh. Never duplicate the prop.",
        "clock": "Play synchronously once. Both clips are nonlooping. Keep both feet grounded.",
        "source": "motion456/landmarks.json, HOH 03. Handedness and lift before transfer come from two synchronized panels. The source was seated and includes freeze frames. Standing stance, digits and timing are independently authored.",
    }
    for role, name in enumerate(CLIPS):
        keys = range(111, 230) if role else range(124)
        gaps = np.array([d[str(i)][name]["grip_gap_mm"] for i in keys])
        hits = [int(i) for i, v in d.items() if v[name]["triangle_crossings"]]
        report["actors"][name] = {
            "offset_m": [0, 0, GAP if role else 0],
            "yaw_degrees": 180 if role else 0,
            "nominal_contact_range": [keys[0], keys[-1]],
            "role": "Receiver, right hand on vertical handle"
            if role
            else "Giver, right palm beneath vessel",
            "crossing_frames": hits,
            "radial_handle_or_floor_gap_range_mm": [
                float(gaps.min()),
                float(gaps.max()),
            ],
            "right_arm": k[name]["Right"],
        }
    report["min_sampled_right_side_vertex_distance_mm"] = min(
        v["nearest_actor_vertices_mm"] for v in d.values()
    )
    report["scope"] = (
        "All keys checked against fitting skin and sole triangles. Bare hand self-contact only at the keys listed in fingers.json. Distance between right sides is vertex-only. No game skin overlays, gloves, sleeves, masks, clothes, secondary physics or interpolation included."
    )
    print(report["actors"])
    (OUT / "pair.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    audit()
    if (OUT / "contact.json").exists():
        report()
