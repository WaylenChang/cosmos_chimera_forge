"""Audit each of the two views across every encoded frame. Save review frames."""

import os
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

tag = os.environ.get("ROOM809", "809")
root = (
    Path(__file__).resolve().parents[2]
    / f"Art/_incoming/motion797/room{tag}"
    / ("review" if tag == "809c" else "framed")
)
meta = json.loads((root / "film-final.json").read_bytes())
video = root / f"Amemori-{tag.upper()}-final.mp4"
stream = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]
    )
)["streams"]
assert len(stream) == 1 and stream[0]["r_frame_rate"] == "30/1"
capture = subprocess.Popen(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-threads",
        "2",
        "-i",
        str(video),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ],
    stdout=subprocess.PIPE,
)
results = []
count = 0
for s in meta["shots"]:
    bounds = []
    selected = []
    for j in range(s["frames"]):
        pic = np.frombuffer(
            capture.stdout.read(1280 * 720 * 3), dtype=np.uint8
        ).reshape(720, 1280, 3)
        for view in range(2):
            cell = pic[:640, view * 640 : (view + 1) * 640]
            # Exclude overlaid camera legend and divider. Measure the subject
            # against the light neutral background independently on both cameras.
            red = cell[..., 0]
            mask = (
                (red < 198) | (red > 242) | (cell[..., 1] < 205) | (cell[..., 2] < 207)
            )
            mask[:48, :145] = False
            mask[:, :4] = mask[:, -4:] = False
            y, x = np.nonzero(mask)
            assert len(x) > 1000, (count, view, len(x))
            bounds.append(
                [int(x.min()), int(y.min()), int(639 - x.max()), int(639 - y.max())]
            )
        if (
            s["clip"].startswith("chr_adv_")
            and j in (12, 17, 27, 33, 39)
            or not s["clip"].startswith("chr_adv_")
            and j
            in [
                max(0, s["event"] - 9),
                s["event"] - 3,
                s["event"],
                s["event"] + 4,
                min(s["frames"] - 1, s["event"] + 12),
            ]
        ):
            selected.append(
                np.array(
                    Image.fromarray(pic).resize((560, 315), Image.Resampling.LANCZOS)
                )
            )
        count += 1
    assert len(selected) == 5
    Image.fromarray(np.vstack(selected)).save(
        root / (s["clip"] + "-review.jpg"), quality=91
    )
    results.append(
        dict(
            clip=s["clip"],
            frames=s["frames"],
            margin=np.min(bounds, axis=0).tolist(),
            touches=[i for i, b in enumerate(bounds) if min(b) <= 4],
        )
    )
assert count == int(meta["frames"]) and not capture.stdout.read(1)
assert capture.wait() == 0
(root / "coverage.json").write_text(json.dumps(results, indent=2), "utf8")
print(count, results)
if tag == "809c":
    assert not any(row["touches"] for row in results)
