"""Compare sampled bare limb crossings before and after replanting, against the same tool triangles."""

import base64
from motion802_stage import HOME, STAGE, OUT, m, read, write, group, np
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion445_skin import test, classify
from motion732_skin import regions, hits


def run():
    _, doc, a = m.read(STAGE / m.MODEL)
    js = (STAGE / "studio.js").read_text("utf8")
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    region = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(region[faces], ["LeftLeg", "RightLeg"]).any(1)]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    cache = {613: read(HOME / "dual/parts.json")["twin"]}

    def part(tag, name):
        tag = {560: 548, 587: 548}.get(tag, tag)
        if tag not in cache:
            cache[tag] = group(js, tag)[2]["parts"]
        obj = cache[tag][name]
        v = np.frombuffer(base64.b64decode(obj["position"]), "<f4").reshape(-1, 3)
        return v, v[np.frombuffer(base64.b64decode(obj["index"]), "<u2").reshape(-1, 3)]

    result = []
    for row in read(OUT / "trial.json"):
        if (
            row.get("adventure")
            or row.get("mode") not in ["run", "jump"]
            or row["family"] == "mobile"
        ):
            continue
        k = row["clip"]
        picks = [row["event"] + i for i in [-4, -2, -1, 0, 1, 2, 3, 6, 10]]
        tools = [
            ("", part(530 if row["camera"] == 542 else row["camera"], row["held"]))
        ]
        if row["family"] == "dual":
            tools.append(("left_", part(613, "left")))
        if row.get("shield"):
            tools.append(("left_", part(530, "shield")))
        for stage, path, digest in [
            ("source", HOME / row["folder"] / row["file"], row["source"]),
            ("packed", OUT / "poses" / (k + ".npz"), row["packed"]),
        ]:
            assert m.digest(path) == digest
            q = dict(np.load(path))
            _, D = fk(doc, a, q)
            mats = (
                np.stack([D[n][np.array(picks) * 4, :3] for n in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(picks), -1, 3)
            )
            for tick, mat in zip(picks, mats):
                pts = skin @ mat
                detail = {key: int(v) for key, v in hits(pts, blocks, checks).items()}
                for prefix, (v, tri) in tools:
                    local = (pts - q[prefix + "origin"][tick * 4]) @ q[
                        prefix + "rotation"
                    ][tick * 4]
                    cand = legs
                    for axis in (0, 2, 1):
                        vals = local[:, axis][cand]
                        cand = cand[
                            (vals.min(1) <= v[:, axis].max())
                            & (vals.max(1) >= v[:, axis].min())
                        ]
                    if len(cand):
                        n = test(local[cand], tri)
                        if n:
                            detail[prefix + "prop_leg"] = int(n)
                result.append(dict(stage=stage, clip=k, tick=tick, issues=detail))
    write(OUT / "limbs.json", result)
    print(len(result), [v for v in result if v["issues"]][:16])


if __name__ == "__main__":
    run()
