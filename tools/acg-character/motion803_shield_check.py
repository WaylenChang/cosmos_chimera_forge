"""Sample actual 802 body triangles on 803 single-hand carriers and alternate heads."""

from motion803_shield import load, OUT, SRC, np, read, write, fk, digest, json
from motion434_screen import skin_mesh
from motion742_check import linear
from motion445_skin import test, classify
from motion732_skin import regions, hits
from motion794_stage import group
import base64
import sys


def triangle(part):
    pts = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
    ids = np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)
    return pts[ids].astype(float)


def screen():
    d, a = load()
    js = (SRC / "studio.js").read_text("utf8")
    heads = {
        k: triangle(v)
        for k, v in json.JSONDecoder()
        .raw_decode(js.split("shield794=", 1)[1])[0]
        .items()
    }
    props = {
        k: triangle(group(js, tag)[2]["parts"][k])
        for k, tag in [("sword", 548), ("axe", 530), ("shield", 530), ("dagger", 605)]
    }
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    region = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    legs = faces[np.isin(region[faces], ["LeftLeg", "RightLeg"]).any(1)]
    results = {}
    for r in read(OUT / "trial.json"):
        k = r["clip"]
        if sys.argv[1:] and not any(x in k for x in sys.argv[1:]):
            continue
        p = OUT / r["file"]
        assert digest(p) == r["source"]
        q = dict(np.load(p))
        nodes, D = fk(d, a, q)
        for side, prefix in [("Right", ""), ("Left", "left_")]:
            world = nodes[side + "Hand"] @ q[prefix + "mount"]
            assert np.max(abs(world[:, :3, 3] - q[prefix + "origin"])) < 1e-7
            assert np.max(abs(world[:, :3, :3] - q[prefix + "rotation"])) < 1e-7
        e = r["event"]
        if r["adventure"]:
            ticks = range(0, r["frames"] // (2 if r["mode"] == "walk" else 3) + 1, 3)
        elif e:
            ticks = sorted(
                set([0, *range(e - 4, e + 9, 2), e + 13, e + 17, r["frames"]])
            )
        else:
            ticks = range(0, r["frames"], 6)
        candidates = {
            "short": (["dagger"] if r.get("mode") == "jump" else ["dagger", "wand"]),
            "medium": ["axe"],
            "hammer": ["hammer"],
            "wand": ["wand"],
        }.get(r.get("variant"))
        tools = (
            {n: heads[n] for n in candidates}
            if candidates
            else {r["held"]: props[r["held"]]}
        )
        if r["shield"]:
            tools["shield"] = props["shield"]
        issues = {}
        for tick in ticks:
            i = tick * 4
            v = skin @ np.stack([D[n][i, :3].T for n in names]).reshape(-1, 3)
            detail = {name: int(num) for name, num in hits(v, blocks, checks).items()}
            world = {}
            for name, tri in tools.items():
                prefix = "left_" if name == "shield" else ""
                t = tri @ q[prefix + "rotation"][i].T + q[prefix + "origin"][i]
                world[name] = t
                cand = legs
                for axis in (0, 2, 1):
                    val = v[:, axis][cand]
                    cand = cand[
                        (val.min(1) <= t[:, :, axis].max())
                        & (val.max(1) >= t[:, :, axis].min())
                    ]
                if len(cand):
                    num = test(v[cand], t)
                    if num:
                        detail[name + "_leg"] = int(num)
            if r["shield"]:
                for name, t in world.items():
                    if name != "shield" and test(t, world["shield"]):
                        detail[name + "_plate"] = True
            if detail:
                issues[tick] = detail
        results[k] = dict(
            samples=len(ticks), ticks=list(ticks), issues=issues, source=r["source"]
        )
        if issues:
            print(k, issues, flush=True)
    print(
        len(results),
        sum(v["samples"] for v in results.values()),
        sum(len(v["issues"]) for v in results.values()),
    )
    write(OUT / ("limbs.json" if not sys.argv[1:] else "focused.json"), results)


if __name__ == "__main__":
    screen()
