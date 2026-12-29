"""Reopen 807. Match exported keys, attachments, clock and visual solver sources."""

from collections import Counter
from motion807_stage import (
    STAGE,
    META,
    OUT,
    HOME,
    CONTROL,
    m,
    read,
    write,
    group,
    np,
    profile,
    verify,
    catalog,
    digest,
)
from motion797_floor import fk
from motion742_check import linear
from motion732_skin import regions, hits
from motion434_screen import fk as skin_pose, skin_mesh


def skin_checks(doc, a, poses):
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    report = {}
    for k, (q, event) in poses.items():
        _, D = skin_pose(doc, a, q)
        n = len(q["time"])
        samples = sorted(
            set(range(0, n, 16))
            | {n - 1}
            | {4 * i for i in range(event - 5, event + 11) if 0 <= 4 * i < n}
        )
        flags = {}
        for i in samples:
            pts = skin @ np.stack([D[name][i, :3] for name in names]).transpose(
                0, 2, 1
            ).reshape(-1, 3)
            issues = {key: int(v) for key, v in hits(pts, blocks, checks).items()}
            if issues:
                flags[i] = issues
        report[k] = dict(samples=len(samples), flags=flags)
    write(OUT / "reaction-skin.json", report)
    print(
        "Reaction screen",
        sum(x["samples"] for x in report.values()),
        "poses",
        sum(len(x["flags"]) for x in report.values()),
        "flagged",
    )


def main():
    verify()
    pins = read(META)
    _, doc, a = m.read(STAGE / m.MODEL)
    clips = {c["name"]: c for c in doc["animations"]}
    b = profile(doc, a)
    plan = read(OUT / "plan.json")
    assert (
        len(clips)
        == len(doc["animations"])
        == plan["total"]
        == 693 + len(plan["added"])
    )
    js = (STAGE / "studio.js").read_text("utf8")
    original = (CONTROL / "studio.js").read_text("utf8")

    def workers(code):
        return code.split("const workerSource415=")[1].split("\n")[0]

    assert workers(original) == workers(js)
    for key in ["weave.c", "weave.wasm", "original.bin", "alternate.bin"]:
        assert pins["inputs"][key] == plan["control"][key]
    menu = catalog(js, "combat794")[2]
    assert menu == read(OUT / "menu.json")["actions"]
    equips = catalog(js, "data805")[2]["clips"]
    rows = read(OUT / "trial.json")
    assert [r["clip"] for r in rows] == plan["revised"] + plan["added"]
    tags, lean, poses = {}, {}, {}
    err = grip = count = 0
    for r in rows:
        k, tag = r["clip"], r["camera"]
        assert (r["stem"] == "unarmed" and k not in equips) or equips.get(k) == r[
            "stem"
        ], k
        c = clips[k]
        assert c["extras"]["events30"] == r["events"] and len(c["channels"]) == 54
        p = HOME / r["folder"] / r["file"]
        assert digest(p) == r["source"], k
        q = dict(np.load(p))
        count += len(q["time"])
        for ch in c["channels"]:
            s = c["samplers"][ch["sampler"]]
            target = ch["target"]
            bone = (
                doc["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            x = a(s["output"]).astype(float)
            delta = np.linalg.norm(x - q[bone], axis=1)
            if bone != "hip":
                delta = np.minimum(delta, np.linalg.norm(x + q[bone], axis=1))
            err = max(
                err,
                float(delta.max()),
                float(abs(a(s["input"]).ravel() - q["time"]).max()),
            )
            q[bone] = x
        if tag:
            if tag not in tags:
                tags[tag] = group(js, tag)[2]
            t = tags[tag]["tracks"][k]
            assert tags[tag]["labels"][k] == r["label"]
            if tag == 446:
                assert len(t) == 1 + r["frames"]
            elif "pose" in t:
                n = (len(t["pose"]) - 1) // (4 * r["frames"])
                assert n in (1, 2)
                if r["family"] == "heavy":
                    assert (
                        np.max(abs(np.asarray(t["pose"])[::n, :3] - q["origin"])) < 1e-6
                    ), k
            for prefix, side in (("", "Right"), ("left_", "Left")):
                if (
                    prefix + "mount" not in t
                    or prefix + "origin" not in q
                    or r["family"] == "mobile"
                ):
                    continue
                if prefix and r["family"] == "shield" and not r.get("shield"):
                    continue
                M, o = fk(q, b, side)[side + "Hand"]
                T = np.array(t[prefix + "mount"]).reshape(4, 4).T
                grip = max(
                    grip,
                    float(np.max(abs(o + M @ T[:3, 3] - q[prefix + "origin"]))),
                    float(np.max(abs(M @ T[:3, :3] - q[prefix + "rotation"]))),
                )
                assert grip < 1e-5, (k, grip)
        if k.startswith("chr_adv_") and r["mode"] in ("walk", "run"):
            delta = fk(q, b)["Neck"][1] - q["hip"]
            tilt = np.degrees(np.arctan2(delta[:, 2], delta[:, 1]))
            lean[k] = [float(tilt.min()), float(tilt.max())]
        if r["family"] == "unarmed" or (
            r["folder"].startswith("reactions")
            and r["stem"]
            in (
                "sword_2h",
                "dual",
                "sword_shield_guard",
                "bow_line",
                "axe_hammer_2h",
                "dagger_wand_1h",
            )
        ):
            poses[k] = (q, r["event"])
    assert err < 5e-7 and min(x[0] for x in lean.values()) > 0 and len(lean) >= 80
    result = dict(
        total=len(clips),
        revised=len(plan["revised"]),
        added=len(plan["added"]),
        samples=count,
        grid_error=err,
        mount_error=grip,
        identical_workers=True,
        branches=dict(Counter(r["family"] for r in rows)),
    )
    print(result, flush=True)
    write(OUT / "verified.json", dict(**result, lean=lean, inputs=pins["inputs"]))
    skin_checks(doc, a, poses)


if __name__ == "__main__":
    main()
