"""Publish the five completed candidates for user inspection, preserving earlier evidence."""

from motion785_stage import OUT, SPEC, SOURCES, m
from motion758_pack import GLB, read, skeleton, channels, require
import json
import csv
import numpy as np
from collections import Counter

old = OUT.with_name("motion773")
new = OUT.with_name("motion786")
inventory = OUT.with_name("motion775")


def table(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (new / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    _, lib, a = read(old / GLB)
    _, doc, b = read(new / GLB)
    assert skeleton(lib)[0] == skeleton(doc)[0]
    same = []
    for x, y in zip(lib["animations"], doc["animations"], strict=True):
        k = x["name"]
        require(y["name"] == k, k)
        ca, cb = channels(x, skeleton(lib)[1]), channels(y, skeleton(doc)[1])
        require(set(ca) == set(cb), k)
        if k not in SPEC:
            require(
                all(
                    np.array_equal(a(t[c]), b(cb[key][c]))
                    for key, t in ca.items()
                    for c in ["input", "output"]
                ),
                k,
            )
            same.append(k)
        else:
            q = dict(np.load(SOURCES[k][1]))
            tested = set()
            for ch in y["channels"]:
                target = ch["target"]
                key = doc["nodes"][target["node"]]["name"]
                if target["path"] == "translation":
                    if key != "Hips":
                        continue
                    key = "hip"
                sampler = y["samplers"][ch["sampler"]]
                src = q[key]
                actual = b(sampler["output"])
                clock = b(sampler["input"]).flatten()
                require(np.allclose(clock, q["time"], atol=1e-6), k + " time")
                if key != "hip":
                    actual = (
                        actual * np.where(np.sum(actual * src, 1) < 0, -1, 1)[:, None]
                    )
                require(abs(src - actual).max() < 1e-5, k + " " + key)
                tested.add(key)
            require(len(tested) == 54, k + " tracks")
    require(len(same) == 213, "scope")
    (new / "delta.json").write_text(
        json.dumps(
            dict(
                unchanged=same,
                replaced=list(SPEC),
                parent=m.digest(old / GLB),
                review="pending user",
            ),
            indent=2,
        )
    )
    actions = {r["clip"]: r for r in table(old / "actions.csv")}
    url = (
        next(iter(actions.values()))["player"]
        .split("&gait=")[0]
        .replace("19584", "19597")
    )
    for k, r in actions.items():
        r["player"] = url + "&gait=" + k[4:]
    for k, (n, count, cam, event, title) in SPEC.items():
        path = OUT / f"views/{k}.json"
        cols = json.loads(path.read_bytes())["cols"]
        require(event in cols, k)
        actions[k] = dict(
            clip=k,
            family=title,
            design=n,
            view=785,
            sampled_frames=len(cols),
            event_frame=event,
            player=url + "&gait=" + k[4:],
            capture=f"../motion785/views/{k}.jpg",
            source_npz_sha256=m.digest(SOURCES[k][1]),
        )
    tracks = json.loads((new / "weapon-tracks.json").read_bytes())
    meshes = json.loads((new / "weapon-meshes.json").read_bytes())
    require(
        len(actions) == 48
        and set(actions) == set(tracks)
        and set(meshes) == {m for v in tracks.values() for m in v["mesh_keys"]},
        "parts",
    )
    write("actions.csv", list(actions.values()))
    rows = table(inventory / "coverage.csv")
    info = {
        781: (
            "motion779/projection.csv | motion620/landmarks.json",
            "partial",
            "motion781_body.py",
            "Rear sleeve and two grips visible in a short interval. No measured contact wrist or depth.",
        ),
        782: (
            "motion780/observations.csv | motion603/landmarks.json",
            "proxy",
            "motion782_body.py",
            "Actual shoulder launch and visible torso. Two-handed joint cues still rely on the piercing shot example.",
        ),
        783: (
            "motion733/observations.csv | motion610/landmarks.json",
            "same_side",
            "motion783_sweep.py",
            "Shared hammer clip. Shoulder, elbow and wrist cues during entry and preparation. Contact wrist obscured.",
        ),
        784: (
            "motion733/observations.csv | motion486/landmarks.json",
            "same_side",
            "motion784_body.py",
            "Visible arm in preparation or recovery. Impact height and depth are authored for 428.",
        ),
    }
    for r in rows:
        k = r["clip"]
        r.update(tracks_match_786=54)
        if k not in SPEC:
            continue
        n, path = SOURCES[k]
        evidence, tier, program, limit = info[n]
        local = path.relative_to(OUT.parent).as_posix()
        r.update(
            state="785",
            room="785",
            design=n,
            source=evidence,
            tier=tier,
            body_file=local,
            arm_file=local,
            program=program,
            verification="786 full grid",
            source_sha256=m.digest(path),
            grid="full",
            linkage="428 bind solve with measured cues",
            limitations=limit,
            next_step="User inspection",
            frames="",
            same_side_samples="",
            priority="Review",
        )
        if n == 782:
            r["video"] += (
                " | " + table(OUT.parent / "motion780/observations.csv")[0]["url"]
            )
        if n == 784:
            r["same_side_samples"] = 3 if k.endswith("front") else 5
    write("coverage.csv", rows)
    counts = Counter(r["tier"] for r in rows)
    print(counts, len(meshes))
    links = "\n".join(
        f"- [{t[4]}]({actions[k]['player']}) · [views]({actions[k]['capture']}) · frame {t[3]}"
        for k, t in SPEC.items()
    )
    (new / "README.md").write_text(
        f"""# Amemori 428 | Player 785, library 786

Local handoff for user inspection. No gameplay data or adopted release changed. There are 218 clips, 158 mapped IDs and 60 proposals. [Import conventions and prior limitations](../motion773/README.md) still apply. Use the files in this directory. [Changes](delta.json) include five replacements and 213 unchanged samplers by clip. [Tracks](weapon-tracks.json) reference {len(meshes)} unique meshes for 48 revised actions. The switch statistics on the dashboard refer to 772. All five new pairs have individual player checks.

{links}

[Evidence](coverage.csv) lists the sources used. Counts are {dict(counts)}. Same-side means an observed chain in at least one phase only. The original event clock is 30 Hz. Use ev_hit once at the listed frame for melee, and a proposed ev_spawn_fx for the launcher. Target samples are local design markers. The launcher's hidden supporting hand required an analogous shot.

- Scythe has 420 mm hand spacing and brief upper arm surface compression estimated up to 1.96 mm.
- Hammer has 490 mm spacing. Inspect the right forearm and short recovery across centre. Only frame 14 triggers damage.
- Launcher static tests do not certify dynamic hair or garments.
- Greatsword uses measured 733 limb regions with 486 blade directions. Both use fixed feet and shift body weight. The projected footage does not establish depth or impact wrist orientation. [Downstroke](../motion784/chr_atk_sword_2h_front.json) and [sweep](../motion784/chr_atk_sword_2h_sweep.json) retain their authored target and original game frame. Inspect wrist rotation at extension.

Final visual acceptance is reserved for the user.
""",
        encoding="utf8",
    )


if __name__ == "__main__":
    main()
