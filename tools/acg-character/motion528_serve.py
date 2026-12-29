"""Serve one pinned motion study with the original room, without the offline solvers."""

import argparse
import json
from pathlib import Path
import amemori_room as room
from amemori_release326 import ENTRY


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tag", type=int)
    p.add_argument("--serve", action="store_true")
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    tag = args.tag
    if tag < 429:
        p.error("motion study required")
    stage = (
        Path(__file__).resolve().parents[2]
        / "Art/_incoming/astraArt18/fitting"
        / f"motion{tag}"
    )
    pins = json.loads((stage / f"{tag}.json").read_bytes())
    port = json.loads((stage / "stage.json").read_bytes())["port"]
    if port != 18812 + tag:
        raise ValueError((tag, port))
    url = f"http://127.0.0.1:{port}"
    room.verify(stage, args.live, pins, url, ENTRY)
    print("Verified", tag, url + ENTRY, flush=True)
    if args.serve:
        room.serve(stage, pins, ENTRY)


if __name__ == "__main__":
    main()
