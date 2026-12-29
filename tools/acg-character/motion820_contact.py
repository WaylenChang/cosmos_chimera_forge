"""Reopen a continuous room recording, including both blend endpoints."""

from motion820_stage import c, STAGE, OUT, read, write, sys
from motion819_sword import h, np, R, triangle, grips
from motion819_glove import audit, _skin, _meshes
from motion445_skin import test
from motion815_heavy import Scan


def screen(folder):
    s = c.Study(STAGE)
    h.b = h.source.b = s.b
    h.kit = {499: s.kit(499)}
    key = "chr_def_sword_2h_guard"
    held = s.track(key)["held"]
    weapon = triangle(h.kit[499]["parts"][held])
    guard = weapon[(weapon[:, :, 1].min(1) > 0.07) & (weapon[:, :, 1].max(1) < 0.25)]
    assert len(guard)
    scanner = Scan(s.d, s.a, dict(camera=499, held=held))
    items = read(folder / "sword_2h.json")
    items = items[next(i for i, row in enumerate(items) if row["local"] == 15) :]
    q = {k: np.array([row["bones"][k] for row in items]) for k in items[0]["bones"]}
    q.update(
        hip=np.array([i["hip"] for i in items]),
        time=np.arange(len(items)) / 30,
        rotation=R.from_quat([i["rot"] for i in items]).as_matrix(),
        origin=np.array([i["origin"] for i in items]),
    )
    ticks = np.arange(len(items))
    samples = list(audit(s, key, q, ticks / 4, "Left")["samples"].values())
    pts, cover = _skin(s, q, ticks / 4, "Left")
    _, _, faces, _, _, gf, _ = _meshes(s, "Left")
    g = grips(q)
    result = dict(
        count=len(items),
        order=[[r["name"], r["local"]] for r in items],
        right_station_mm=[float(f(g["Right"][0][:, 1]) * 1000) for f in (min, max)],
        edge_mm=min(i["edge_min_mm"] for i in samples),
        blade=[j for j, i in enumerate(samples) if i["state"] in ("crossing", "edge")],
        guard=[
            j
            for j, (b, cov) in enumerate(zip(pts, cover))
            if test(b[faces], guard) or test(cov[gf], guard)
        ],
        skin={str(round(float(k) * 4)): v for k, v in scanner.audit(q, ticks).items()},
    )
    write(folder / "sword-contact.json", result)
    print({k: v for k, v in result.items() if k != "order"})


if __name__ == "__main__":
    screen(OUT / sys.argv[1])
