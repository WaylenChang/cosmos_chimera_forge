"""Optional public visual stream analysis. No source file, audio or pose tracks."""

import argparse
from hashlib import sha256
import json
import subprocess
import numpy as np
import cv2

from motion444_video import MODEL, MODEL_HASH, OUT, detector, summary


def sample(url, start, stop, max_height):
    stream = (
        subprocess.check_output(
            [
                "yt-dlp",
                "--no-cache-dir",
                "--no-playlist",
                "--no-warnings",
                "--socket-timeout",
                "8",
                "--retries",
                "0",
                "-f",
                f"bestvideo[height<={max_height}][acodec=none]",
                "-g",
                url,
            ],
            timeout=25,
        )
        .decode()
        .strip()
    )
    if not stream.startswith("https://") or "\n" in stream:
        raise ValueError("Expected a single public HTTPS video-only rendition")
    count = stop + 1 - start
    try:
        process = subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-discard:a",
                "all",
                "-ss",
                str(start / 30),
                "-i",
                stream,
                "-map",
                "0:v:0",
                "-an",
                "-vf",
                "fps=30,scale=566:318",
                "-frames:v",
                str(count),
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            timeout=28,
            capture_output=True,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("Video-only playback timed out") from None
    if process.returncode:
        raise RuntimeError("No public frames obtained")
    return np.frombuffer(process.stdout, np.uint8).reshape(count, 318, 566, 3)


SOURCES = {
    "chr_shield_break": {
        "url": "https://www.youtube.com/watch?v=rBoFiM82TyA",
        "uploader": "TechGameTips",
        "game": "The Legend of Zelda: Breath of the Wild",
        "phases": [
            ("hold", 10592, 10613),
            ("incoming beam", 10614, 10617),
            ("break and glare", 10618, 10627),
            ("stagger", 10628, 10644),
            ("regain balance", 10645, 10664),
        ],
        "crop": (42, 164, 194, 316),
        "body_filter": (73, 153, 204, 280, 222),
    },
    "chr_block_hit": {
        "url": "https://www.youtube.com/watch?v=j2lKKw9Jpt0",
        "uploader": "capcomasia",
        "game": "Monster Hunter Wilds",
        "phases": [
            ("brace", 466, 482),
            ("contact window", 483, 494),
            ("displacement", 495, 506),
            ("after", 507, 520),
        ],
        "crop": (166, 130, 419, 318),
        "body_filter": (216, 360, 180, 306, 234),
    },
}


def study(name, height):
    source = SOURCES[name]
    phases = source["phases"]
    start, stop = phases[0][1], phases[-1][2]
    imgs = sample(source["url"], start, stop, height)
    a, b = (
        detector(imgs, source["crop"], mode, source["body_filter"])
        for mode in (False, True)
    )
    report = [
        dict(
            label=label,
            first=i,
            last=j,
            **summary(a[i - start : j - start + 1], b[i - start : j - start + 1]),
        )
        for label, i, j in phases
    ]
    payload = dict(
        **{k: v for k, v in source.items() if k != "phases"},
        clip=name,
        fps=30,
        height_limit=height,
        scaled_dimensions=[566, 318],
        pixel_sha256=sha256(imgs.tobytes()).hexdigest(),
        phases=report,
        model_sha256=MODEL_HASH,
        summary=summary(a, b),
    )
    print(name, payload["summary"]["detected"], payload["summary"]["all_core"])
    (OUT / (name + ".json")).write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", choices=SOURCES)
    parser.add_argument("--max-height", type=int, default=480)
    args = parser.parse_args()
    if sha256(MODEL.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError("Unexpected model")
    cv2.setNumThreads(1)
    OUT.mkdir(parents=True, exist_ok=True)
    study(args.clip, args.max_height)
