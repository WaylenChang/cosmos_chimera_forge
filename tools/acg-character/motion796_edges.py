"""Measure outer margins on the 640px square views of each fitted replay."""

import subprocess
import sys
from pathlib import Path
import numpy as np


def margins(file):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "2",
            "-i",
            str(file),
            "-vf",
            "crop=1280:640:0:0,scale=640:320",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "pipe:1",
        ]
    )
    frames = np.frombuffer(data, dtype=np.uint8).reshape(-1, 320, 640, 3)
    out = []
    for x in [0, 320]:
        img = frames[:, :, x : x + 320].astype("int16")
        mask = np.max(abs(img - [220, 230, 232]), axis=-1) > 19
        mask[:, :, 0:3] = False
        mask[:, :, 317:] = False
        mask[:, :24, :63] = False
        t, y, h = np.nonzero(mask)
        assert len(np.unique(t)) == len(frames)
        out.append(
            [int(m) * 2 for m in (h.min(), 319 - h.max(), y.min(), 319 - y.max())]
        )
    return out


if __name__ == "__main__":
    for file in sorted(Path(sys.argv[1]).glob("chr*.mp4")):
        if file.stat().st_size > 4096:
            print(file.name, margins(file), flush=True)
