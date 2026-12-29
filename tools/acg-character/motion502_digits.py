"""Cross-digit triangle intersections on each mounted bare clip at 30 Hz."""

from pathlib import Path
import json
import csv
import sys
import time
import os
import html
from collections import Counter
import watch407

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion502"


def page(folder, worker, info, failure="", complete=False):
    meta = "" if complete or failure else '<meta http-equiv="refresh" content="12">'
    rows = info["rows"]
    table = "".join(
        f"<tr><td><a href='../pairs/{r['clip']}.json'>{r['clip']}</a><td>{r['frames']}<td>{r['Left']}<td>{r['Right']}<td><a href='../../motion{r['study']}/views/{r['clip']}.jpg'>穿衣</a>"
        for r in reversed(rows)
    )
    watch407.write(
        folder,
        "status.html",
        f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{meta}<title>雨森 · 五指交穿</title>
<style>body{{width:min(940px,94%);margin:3vw auto;font:16px/1.6 system-ui;color:#182c44;background:#eff4f7}}a{{color:#07635c}}table{{background:white;width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:.55em;border-bottom:1px solid #dee6ec}}progress{{width:100%}}</style>
雨森 502　／　<a href="../../motion438/index.html">動作總表</a>　／　<a href="worker.log">工作紀錄</a>
<h2>{html.escape(failure or info["stage"])}</h2><progress max="93" value="{len(rows)}"></progress>
<p>445 與 475 空手試作逐幀重建手部皮膚。左右分別計有交穿的幀數，含不同手指之間、各指與手掌。排除共頂點及同指彎折。不含手套與修形。最後以畫面為準。</p>
<p>監看 {os.getpid()}　工作 {worker}　{time.strftime("%H:%M:%S")}</p><table><tr><th>動作<th>幀數<th>左手<th>右手<th>檢視{table}</table></html>""",
    )


def test_points(p, f, ids, labels):
    import numpy as np
    from scipy.spatial import cKDTree
    from motion430_fist import intersections

    tri = p[f]
    lo, hi = tri.min(1), tri.max(1)
    c = (lo + hi) * 0.5
    r = ((hi - lo) * 0.5).max(1)
    pairs = []
    for idx, u in enumerate(ids):
        for v in ids[idx + 1 :]:
            a = u[((hi[u] >= lo[v].min(0)) & (lo[u] <= hi[v].max(0))).all(1)]
            if not len(a):
                continue
            b = v[((hi[v] >= lo[a].min(0)) & (lo[v] <= hi[a].max(0))).all(1)]
            if not len(b):
                continue
            coo = cKDTree(c[a]).sparse_distance_matrix(
                cKDTree(c[b]),
                r[a].max() + r[b].max(),
                p=np.inf,
                output_type="coo_matrix",
            )
            i, j = a[coo.row], b[coo.col]
            keep = ((hi[i] >= lo[j]) & (hi[j] >= lo[i])).all(1)
            i, j = i[keep], j[keep]
            keep = ~(f[i, :, None] == f[j, None, :]).any((1, 2))
            if keep.any():
                pairs.append([i[keep], j[keep]])
    if not pairs:
        return Counter()
    return intersections(p, f, labels, np.concatenate(pairs, axis=1))


def run(short=False):
    import numpy as np
    from motion429_hands import SIDES, DIGITS
    from motion430_fist import deform, surface, intersections, candidates
    from motion434_screen import fk
    from motion430_stage import release, require, MODEL
    from human_deformation import read

    t = time.perf_counter()
    # Reproduce the archived 445/475 comparison independently of later trials.
    # Replacement checks have separate digit receipts under motion569.
    palms = {r["clip"] for r in json.loads((ART / "motion475/trial.json").read_bytes())}
    control = json.loads((ART / "motion445/trial.json").read_bytes())
    rows = [
        dict(clip=r["clip"], study="475" if r["clip"] in palms else "445")
        for r in control
    ]
    require(len(rows) == 93 and {r["study"] for r in rows} == {"445", "475"}, "scope")
    if not short:
        watch407.publish("準備空手皮膚", [])
    records = []
    out = OUT / "pairs"
    out.mkdir(exist_ok=True, parents=True)
    meshes = {}
    for row in rows:
        k, tag = row["clip"], row["study"]
        root = ART / ("motion" + tag)
        base = ART / "astraArt18/fitting" / root.name
        path = root / "views" / (k + ".json")
        data = json.loads(path.read_bytes())
        frames = data["frames"]
        require(
            data["entry"] == data["clip"] == k
            and data["bare"]
            and len(frames) == data["n"]
            and all(abs(x["time"] - i / 30) < 1e-5 for i, x in enumerate(frames)),
            "mount",
        )
        pins = json.loads((base / (tag + ".json")).read_bytes())["inputs"]
        served = json.loads((base / data["folder"] / "served.json").read_bytes())
        require(
            served
            == {
                "studio.js": pins["studio.js"],
                "amemori_sumiha-astra_fit.glb": pins[MODEL],
            },
            "wrong room",
        )
        if tag not in meshes:
            require(release.digest(base / MODEL) == pins[MODEL], "model")
            _, d, a = read(base / MODEL)
            meshes[tag] = d, a, {s: surface(d, a, s) for s in SIDES}
        d, a, surfaces = meshes[tag]
        q = {
            b: np.array([x["joints"][b][3:] for x in frames])
            for b in frames[0]["joints"]
        }
        q.update(time=np.arange(len(frames)), hip=np.zeros((len(frames), 3)))
        _, delta = fk(d, a, q)
        rec = dict(clip=k, study=tag, frames=len(frames))
        result = {}
        for s in SIDES:
            if not short:
                watch407.publish(f"{len(records)} / 93 · {k} · {s}", records)
            f, labels, g, x = surfaces[s]
            ids = [
                np.flatnonzero([name.startswith(label) for name in labels])
                for label in (*DIGITS, "Hand")
            ]
            require(sum(map(len, ids)) == len(f) and min(map(len, ids)) > 0, "grouping")
            hits = {}
            for i in range(len(frames)):
                p = deform(g, {name: delta[name][i] for name in g}, len(x))
                count = test_points(p, f, ids, labels)
                if count:
                    hits[i] = dict(count)
                if short and i == 0:
                    full = intersections(p, f, labels, candidates(p, f))
                    keep = {
                        key: n
                        for key, n in full.items()
                        if len(
                            {
                                next(
                                    prefix
                                    for prefix in (*DIGITS, "Hand")
                                    if label.startswith(prefix)
                                )
                                for label in key.split("/")
                            }
                        )
                        > 1
                    }
                    require(keep == dict(count), "broad phase mismatch")
            rec[s] = len(hits)
            result[s] = hits
        records.append(rec)
        print(rec, round(time.perf_counter() - t, 2), flush=True)
        if short:
            if len(records) == 2:
                break
        else:
            watch407.write(
                out,
                k + ".json",
                json.dumps(
                    dict(summary=rec, receipt=release.digest(path), hits=result),
                    indent=1,
                ),
            )
    if not short:
        require(sum(x["frames"] for x in records) == 4149, "steps")
        with (OUT / "summary.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]))
            w.writeheader()
            w.writerows(records)
        watch407.publish("93 / 93 · 已量測，待目視比對", records, True)


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        run()
    elif sys.argv[1] == "check":
        run(True)
    else:
        if sys.argv[1] not in ("test", "run"):
            raise ValueError("mode")
        test = sys.argv[1] == "test"
        job = OUT / ("drill" + str(time.time_ns()) if test else "capture")
        job.mkdir(parents=True)
        watch407.page = page
        watch407.guard(job, Path(__file__).name, test)
        if test:
            if not all(
                "exited (7)" in (job / p).read_text(encoding="utf8")
                for p in ["status.html", "alarm.txt"]
            ):
                raise ValueError("drill")
            print("Verified failure drill")
