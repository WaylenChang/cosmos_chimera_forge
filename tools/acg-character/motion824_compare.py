"""Compare physical working points at equal event times on the two served studies."""

from pathlib import Path
import json
import base64
import numpy as np
from scipy.spatial.transform import Rotation

HOME = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = HOME / "motion824" / "824g"


def read(p):
    return json.loads(p.read_text("utf8"))


def trajectory(tag):
    path = HOME / "astraArt18" / "fitting" / ("motion" + tag) / "studio.js"
    js = path.read_text("utf8")
    source = read(HOME / "motion824/heavy/823f.json")["rows"]
    clocks = read(OUT / "clock.json")
    data = {}
    for cam in (499, 510, 516, 529, 572, 601, 618, 627):
        marker = f"const props{cam}=packed815("
        g, _ = json.JSONDecoder().raw_decode(js, js.index(marker) + len(marker))
        for k, track in g["tracks"].items():
            if k not in source or k not in clocks:
                continue
            x = np.frombuffer(base64.b64decode(track["pose"]), dtype="<f8").reshape(
                -1, 7
            )
            point = source[k]["working_point_m"]
            pos = (
                Rotation.from_quat(x[:, 3:]).apply(np.tile(point, (len(x), 1)))
                + x[:, :3]
            )
            rate, rem = divmod(len(x) - 1, clocks[k]["end"])
            assert not rem and rate in (4, 8)
            (t,) = clocks[k]["events"]
            # Integrate arc length over each interval. Keep the ground frame.
            v = (
                np.linalg.norm(np.diff(pos, axis=0), axis=-1).reshape(-1, rate).sum(1)
                * 30
            )
            data[k] = dict(
                tick=t,
                position=pos[rate * t].tolist(),
                mps=v[t - 3 : t + 3].round(5).tolist(),
            )
    return data


def compare():
    a, b = trajectory("823f"), trajectory("824g")
    assert a.keys() == b.keys() and len(a) == 105
    for k, row in a.items():
        assert row["tick"] == b[k]["tick"]
        assert np.allclose(row["position"], b[k]["position"], atol=1e-8, rtol=0)
    print(
        "Faster approach",
        sum(a[k]["mps"][2] < b[k]["mps"][2] for k in a),
        "slower exit",
        sum(a[k]["mps"][3] > b[k]["mps"][3] for k in a),
    )
    for k in (
        "chr_atk_axe_hammer_2h_sweep_r",
        "chr_atk_sword_2h_sweep_r",
        "chr_atk_axe_hammer_2h_front",
    ):
        print(k, a[k]["mps"], b[k]["mps"])
    (OUT / "impact.json").write_text(
        json.dumps(dict(before=a, after=b), indent=1), encoding="utf8"
    )
    old = read(OUT.parent / "find.json")
    rows = read(OUT / "arms.json")
    for label in ("up", "pole"):
        for th in (0, 0.02):
            print(
                label,
                th,
                len(
                    {
                        r[3]
                        for r in old
                        if r[0] == "chest" and r[1] == label and r[2] > th
                    }
                ),
            )
    for k in [
        "chr_atk_sword_2h_jump_left",
        "chr_atk_axe_hammer_2h_sweep_r",
        "chr_adv_axe_hammer_2h_idle",
        "chr_atk_spear_2h_rise",
    ]:
        print(k, rows[k]["Left"])
    print(
        "max pole",
        max(v[side]["pole"] for v in rows.values() for side in ["Left", "Right"]),
    )
    print(
        "end", max(v[side]["end"] for v in rows.values() for side in ["Left", "Right"])
    )
    print(
        "branch flags",
        [
            j["destination"]
            for actions in read(OUT / "joins.json").values()
            for j in actions
            if j["method"] == "branch" and j["raw"]["flag"]
        ],
    )


if __name__ == "__main__":
    compare()
