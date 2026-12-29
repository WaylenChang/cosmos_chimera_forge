"""Follow forward attacks in the two-camera reel. Validate clip identity and frame count before joining."""

import json
import subprocess
from pathlib import Path
from motion802_stage import OUT, STAGE, REV, read, write, m
import motion798_film as movie
from measure328 import run
from motion794_stage import once


def moving():
    original = read(OUT / "film-final.json")
    repair = OUT / "moving"
    repair.mkdir(exist_ok=True)
    write(repair / "trial.json", read(OUT / "trial.json"))
    write(repair / "verified.json", read(OUT / "verified.json"))
    movie.OUT = repair
    shots = original["shots"]
    selected = [
        r for r in shots if r.get("mode") in ("roll", "run") and not r.get("adventure")
    ]
    assert len(selected) == 7
    movie.PLAN = []
    for r in selected:
        cam = 2.07 if r["family"] == "heavy" else 1.74
        if r["held"] == "spear":
            cam = 2.19
        tpl = (r["clip"][4:], r["title"], cam, 1.08, 0.42)
        if r.get("right"):
            tpl += (r["right"], r["left"])
        movie.PLAN.append(tpl)

    def capture(candidate, parity, room, strip, edit):
        def patch(code, probe, folder):
            src = Path(movie.__file__).with_suffix(".js").read_text("utf8")
            fixed = once(
                src,
                "const center=new THREE.Vector3(0,row.height,row.depth).applyMatrix4(v.clone.matrixWorld);",
                """
     const hip=v.clone.worldToLocal(new THREE.Vector3().setFromMatrixPosition(v.bones.get('Hips').matrixWorld));
     const center=new THREE.Vector3(0,row.height,row.depth+hip.z*.86).applyMatrix4(v.clone.matrixWorld);
""",
            )
            fixed = once(
                fixed, "row.clip==='chr_atk_dual_cross'", "row.clip==='chr_atk_dash_r'"
            )
            fixed = once(fixed, "[1.38,.44,3.8]", "[-1.85,.47,3.8]")
            return once(edit(code, probe, folder), json.dumps(src), json.dumps(fixed))

        return run(candidate, parity, room, strip, patch)

    movie.run = capture
    movie.film()
    amended = read(repair / "film-final.json")
    substitutions = {r["clip"]: r for r in amended["shots"]}
    items = []
    for row in shots:
        name = row["clip"]
        rec = amended if name in substitutions else original
        if name in substitutions:
            row = substitutions[name]
        items.append(dict(row, folder=rec["folder"], follow=rec is amended))
    lst = STAGE / amended["folder"] / "program.txt"
    lst.write_text(
        "".join("file '../" + r["folder"] + "/" + r["clip"] + ".mp4'\n" for r in items)
    )
    target = OUT / f"Amemori-{REV}-review.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(lst),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(target),
        ],
        check=True,
    )
    (stream,) = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(target)]
        )
    )["streams"]
    assert stream["nb_frames"] == original["frames"] and stream["codec_type"] == "video"
    assert int(stream["nb_frames"]) == sum(r["frames"] for r in items)
    write(
        OUT / "program.json",
        dict(
            name=target.name,
            sha256=m.digest(target),
            seconds=stream["duration"],
            frames=int(stream["nb_frames"]),
            shots=items,
        ),
    )
    print(target)


if __name__ == "__main__":
    moving()
