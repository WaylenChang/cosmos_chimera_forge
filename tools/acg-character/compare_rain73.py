"""Compare a new 73-compatible capture with the pinned 73 or 72 control."""
import argparse
from pathlib import Path

from verify_rain73 import (MODEL, ROUTE, check_frames, compare, digest,
                           load, require, rows, verify)


def compare_run(folder, baseline):
    source = verify(73, summary=False)
    control = source / ("soft" if baseline == 73 else "before")
    require(folder.resolve() != control.resolve(), "Choose a different candidate")
    require((folder / "done.txt").read_text().strip() == "159", "Incomplete candidate capture")
    expected = {ROUTE: digest(folder.parent / MODEL), "studio.js": digest(folder.parent / "studio.js")}
    require(load(folder / "served.json") == expected, "Candidate player or model drift")
    catalog = load(source / "final/catalog.json")
    data = rows(folder / "audit.jsonl", catalog)
    reference = rows(control / "audit.jsonl", catalog)
    for i, (_, name, _) in enumerate(catalog):
        check_frames(load(control / f"{i}.json"), load(folder / f"{i}.json"), name, i)
    print(f"Candidate vs {baseline}: group, affected control, affected candidate, new, higher, pairs control, pairs candidate")
    for record in compare(reference, data):
        print(*record)
    print("Compare self-contact and strain separately. Inspect held and moving views.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Capture folder directly under the candidate room")
    parser.add_argument("--baseline", type=int, choices=(72, 73), default=73)
    args = parser.parse_args()
    compare_run(args.folder, args.baseline)
