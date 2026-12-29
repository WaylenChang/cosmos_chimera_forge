"""Check the evaluated free-hand skin through touchdown and sampled reactions."""

from motion803_stage import STAGE, OUT, HOME, read, write, m, np
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion732_skin import regions, hits


def audit():
    _, doc, a = m.read(STAGE / m.MODEL)
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    arm = np.char.startswith(labels, "Right") & ~np.isin(
        labels, ["RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes"]
    )
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    report = []
    for row in read(HOME / "support/trial.json"):
        if row["family"] != "unarmed":
            continue
        q = dict(np.load(HOME / "support" / row["file"]))
        _, D = fk(doc, a, q)
        sel = set(range(0, len(q["time"]), 16))
        if row["mode"] == "jump":
            sel.update(range(160, 197))
        elif row["event"]:
            sel.update(range(44, 80, 4))
        for i in sorted(sel):
            pts = skin @ np.stack([D[n][i, :3] for n in names]).transpose(
                0, 2, 1
            ).reshape(-1, 3)
            issue = {k: int(v) for k, v in hits(pts, blocks, checks).items()}
            report.append(
                dict(
                    clip=row["clip"],
                    tick=i / 4,
                    issues=issue,
                    hand=float(pts[arm, 1].min()),
                    floor=float(pts[:, 1].min()),
                )
            )
    write(OUT / "unarmed-skin.json", report)
    print(
        len(report),
        sum(bool(a["issues"]) for a in report),
        min(a["hand"] for a in report),
        min(a["floor"] for a in report),
    )
    print([a for a in report if a["issues"]][:6])


if __name__ == "__main__":
    audit()
