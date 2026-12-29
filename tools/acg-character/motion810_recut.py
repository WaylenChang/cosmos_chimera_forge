"""Replace only the cropped spear view, preserving the other live captures."""

import json
import re
import subprocess
from shutil import copyfile

from motion810_stage import OUT, STAGE, TAG, read, write, digest


def assemble():
    assert TAG == "810f"
    previous = OUT / "review-first"
    extra = OUT / "review-spear"
    dest = OUT / "review"
    assert not dest.exists()
    take = "chr_adv_spear_2h_run"
    old, new = [read(path / "film-final.json") for path in (previous, extra)]
    assert [
        row["clip"] for row in read(previous / "coverage.json") if row["touches"]
    ] == [take]
    assert (
        read(previous / "verified.json")
        == read(extra / "verified.json")
        == read(OUT / "verified.json")
    )
    assert (
        read(previous / "trial.json")
        == read(extra / "trial.json")
        == read(OUT / "trial.json")
    )
    (replacement,) = new["shots"]
    assert replacement["clip"] == take
    parts, sources, tracks = [], {}, []
    for row in old["shots"]:
        clip = row["clip"]
        assert re.fullmatch(r"chr_\w+", clip)
        if clip == take:
            assert (
                dict(row, radius=replacement["radius"], depth=replacement["depth"])
                == replacement
            )
            row = replacement
        folder = (new if clip == take else old)["folder"]
        assert re.fullmatch(r"match\d+", folder)
        src = (STAGE / folder / (clip + ".mp4")).resolve(strict=True)
        assert src.is_relative_to(STAGE.resolve()) and "'" not in str(src)
        tracks.append("file '" + src.as_posix() + "'\n")
        parts.append(row)
        sources[clip] = dict(folder=folder, sha256=digest(src))
    dest.mkdir()
    for name in ("verified.json", "trial.json", "views.js"):
        copyfile(extra / name, dest / name)
    (dest / "inputs.txt").write_text("".join(tracks), "utf8")
    target = dest / "Amemori-810F-final.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(dest / "inputs.txt"),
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
    assert stream["r_frame_rate"] == "30/1" and int(stream["nb_frames"]) == sum(
        row["frames"] for row in parts
    )
    write(
        dest / "film-final.json",
        dict(
            sources=sources,
            frames=stream["nb_frames"],
            seconds=stream["duration"],
            sha256=digest(target),
            shots=parts,
        ),
    )


if __name__ == "__main__":
    assemble()
