"""Check actual 30 Hz mixed poses captured with the room buttons."""

from motion819_stage import c, STAGE, TAG, OUT, read, write
from motion819_sword import grips, h, np, R, triangle
from motion819_glove import audit, _skin, _meshes
from motion445_skin import test
import sys


def run(folder):
    recordings = {}
    for step in read(OUT / folder / "steps.json"):
        for row in step["rows"]:
            t = row.get("transfer")
            if not t:
                continue
            k = t["from"] + "->" + row["name"]
            recordings.setdefault(k, []).append((row["local"], t))
    s = c.Study(STAGE)
    h.b = h.source.b = s.b
    data = {}
    for k, series in recordings.items():
        items = [i for _, i in series]
        q = {
            name: np.array([i["bones"][name] for i in items])
            for name in items[0]["bones"]
        }
        q.update(
            hip=np.array([i["hip"] for i in items]),
            time=np.arange(len(items)) / 120,
            rotation=R.from_quat([i["rot"] for i in items]).as_matrix(),
            origin=np.array([i["origin"] for i in items]),
        )
        g = grips(q)
        r = data[k] = dict(
            ticks=[round(t, 4) for t, _ in series],
            left_mm=(g["Left"][0] * 1000).round(3).tolist(),
            right_mm=(g["Right"][0] * 1000).round(3).tolist(),
        )
        print(k, len(series), [round(p[1]) for p in r["left_mm"]], flush=True)
        from motion815_heavy import Scan

        dst = k.split("->")[1]
        cam = s.menu[dst]["camera"]
        h.kit = {cam: s.kit(cam)}
        part = s.track(dst)["held"]
        scanner = Scan(s.d, s.a, dict(held=part, camera=cam))
        flags = scanner.audit(q, np.arange(len(series)))
        r["skin_flags"] = {str(int(float(t) * 4)): d for t, d in flags.items()}
        print(r["skin_flags"], flush=True)
        if "sword_2h" not in k:
            continue
        key = "chr_def_sword_2h_guard"
        ticks = np.arange(len(series)) * 0.25
        samples = list(audit(s, key, q, ticks, "Left")["samples"].values())
        r["edge_mm"] = min(i["edge_min_mm"] for i in samples)
        r["blade_hits"] = [
            j for j, i in enumerate(samples) if i["state"] in ("crossing", "edge")
        ]
        tri = triangle(s.kit(499)["parts"][s.track(key)["held"]])
        guard = tri[(tri[:, :, 1].min(1) > 0.07) & (tri[:, :, 1].max(1) < 0.25)]
        assert len(guard) > 0
        pts, cover = _skin(s, q, ticks, "Left")
        _, _, faces, _, _, gf, _ = _meshes(s, "Left")
        r["guard_hits"] = [
            j
            for j, (b, cov) in enumerate(zip(pts, cover))
            if test(b[faces], guard) or test(cov[gf], guard)
        ]
        print(r["edge_mm"], r["blade_hits"], r["guard_hits"], flush=True)
    write(OUT / "transfer.json", data)
    check(data, TAG)


def check(data, tag):
    # Require each intended route. A duplicate capture cannot stand in for a
    # missing transfer. Retain the rejected B and C records for comparison.
    routes = [
        ("adv_sword_2h_idle", "def_sword_2h_guard"),
        ("adv_sword_2h_walk", "def_sword_2h_guard"),
        ("adv_sword_2h_run", "def_sword_2h_block"),
        ("def_sword_2h_block", "adv_sword_2h_walk"),
        ("def_sword_2h_block", "adv_sword_2h_run"),
        ("adv_axe_hammer_2h_walk", "def_axe_hammer_2h_guard"),
    ]
    for start, end in routes:
        key = f"chr_{start}->chr_{end}"
        r = data[key]
        assert r["ticks"] == list(range(11)), key
        if tag == "819d":
            assert not r["skin_flags"], (key, r["skin_flags"])
        sword = "sword_2h" in key
        if sword:
            assert r["edge_mm"] > 2 and not r["blade_hits"] and not r["guard_hits"], key
        assert all(
            abs(y - (52 if sword else 415)) < 0.01 for x, y, z in r["right_mm"]
        ), key
        start_y, end_y = (-52, 605) if sword else (-280, 310)
        path = [xyz[1] for xyz in r["left_mm"]]
        if start.startswith("def_"):
            path.reverse()
        assert abs(path[0] - start_y) < 0.01 and abs(path[-1] - end_y) < 0.1, key
        assert all(
            -0.01 <= b - a < 0.3 * (end_y - start_y) for a, b in zip(path, path[1:])
        ), key


if __name__ == "__main__":
    run(sys.argv[1])
