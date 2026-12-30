"""Compare registered binary silhouettes in one view. Never fit or approve a model."""

import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image


# Bit 0 is the reference, bit 1 the candidate. Unknown pixels have their own color.
COLORS = {
    "background": (23, 30, 42),
    "missing": (0, 189, 221),
    "excess": (255, 118, 60),
    "overlap": (225, 231, 238),
    "excluded": (104, 87, 127),
}


CHANGE_COLORS = {
    "unchanged_match": COLORS["background"],
    "fixed": (48, 212, 149),
    "new_error": (255, 76, 127),
    "persistent_error": (255, 211, 105),
    "excluded": COLORS["excluded"],
}


def difference_map(first, second, known):
    codes = first.astype(np.uint8) + 2 * second.astype(np.uint8)
    codes[~known] = 4
    return codes


def save_map(path, codes, colors):
    palette = np.array(list(colors.values()), dtype=np.uint8)
    Image.fromarray(palette[codes]).save(path)


def read_mask(path):
    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw)) as image:
        if (image.format != "PNG" or image.mode not in ("1", "L")
                or "transparency" in image.info or image.n_frames != 1):
            raise ValueError(f"{path} must be one opaque grayscale PNG")
        values = np.asarray(image.convert("L"))
    if ((values != 0) & (values != 255)).any():
        raise ValueError(f"{path} must contain only 0 and 255")
    return values == 255, {"file": path.name, "sha256": hashlib.sha256(raw).hexdigest()}


def edges(row, known, center):
    """Use only a continuous face interval with two observable outside neighbors."""
    x = np.flatnonzero(row & known)
    if not len(x):
        return None
    lo, hi = int(x[0]), int(x[-1])
    if not 0 < lo < center < hi < len(row) - 1:
        return None
    if hi - lo + 1 != len(x) or not known[lo - 1] or not known[hi + 1]:
        return None
    return lo, hi


def face_sections(reference, candidate, known, anchors):
    center, eye, chin = anchors
    height, width = reference.shape
    if not (0 < center < width - 1 and 0 <= eye < chin < height):
        raise ValueError("Expected an interior center X and eye Y above chin Y inside the frame")
    rows = []
    for percent in (50, 65, 75, 85, 95):
        y = eye + round((chin - eye) * percent / 100)
        ref = edges(reference[y], known[y], center)
        test = edges(candidate[y], known[y], center)
        delta = None
        if ref and test:
            delta = {"image_left": ref[0] - test[0], "image_right": test[1] - ref[1]}
        rows.append({"percent": percent, "y": y, "reference_x": ref,
                     "candidate_x": test, "outward_px": delta})
    if len({r["y"] for r in rows}) != len(rows):
        raise ValueError("Eye-to-chin span too small for five distinct sections")
    return rows


def compare(reference, candidate, known, anchors=None):
    codes = difference_map(reference, candidate, known)
    counts = dict(zip(COLORS, np.bincount(codes.ravel(), minlength=5).tolist()))
    if counts["missing"] + counts["overlap"] == 0:
        raise ValueError("No visible reference pixels in the known region")
    if counts["excess"] + counts["overlap"] == 0:
        raise ValueError("No visible candidate pixels in the known region")
    union = counts["overlap"] + counts["missing"] + counts["excess"]
    result = {"pixels": counts, "iou": counts["overlap"] / union}
    if anchors:
        result["sections"] = face_sections(reference, candidate, known, anchors)
    return result, codes


def run(args):
    inputs, masks = {}, {}
    for name in ("reference", "current", "before", "valid"):
        path = getattr(args, name)
        if path:
            masks[name], inputs[name] = read_mask(path)
    ref = masks["reference"]
    if any(mask.shape != ref.shape for mask in masks.values()):
        raise ValueError("Register all masks on the same canvas first")
    known = masks["valid"] if args.valid else np.ones_like(ref)
    report = {
        "view": args.view, "part": args.part, "size_wh": ref.shape[::-1],
        "inputs": inputs, "colors_rgb": COLORS, "front_face": args.front_face,
    }
    maps = {}
    for name in ("before", "current"):
        if name in masks:
            report[name], maps[name] = compare(ref, masks[name], known, args.front_face)
    if args.before:
        changes = difference_map(masks["before"] ^ ref, masks["current"] ^ ref, known)
        report["change"] = {
            "iou_delta": report["current"]["iou"] - report["before"]["iou"],
            "fixed_px": int((changes == 1).sum()),
            "new_error_px": int((changes == 2).sum()),
            "persistent_error_px": int((changes == 3).sum()),
            "colors_rgb": CHANGE_COLORS,
        }

    # Finish input validation first. Never replace a previous run.
    args.out.mkdir(parents=True, exist_ok=False)
    for name, codes in maps.items():
        save_map(args.out / f"{name}.png", codes, COLORS)
    if args.before:
        save_map(args.out / "change.png", changes, CHANGE_COLORS)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="Registered sheet mask (white subject)")
    parser.add_argument("current", type=Path, help="Matched render mask (white subject)")
    parser.add_argument("--before", type=Path, help="Authorized prior render on the same canvas")
    parser.add_argument("--valid", type=Path, help="White where comparison is valid")
    parser.add_argument("--view", required=True)
    parser.add_argument("--part", required=True)
    parser.add_argument("--front-face", type=int, nargs=3, metavar=("CENTER_X", "EYE_Y", "CHIN_Y"))
    parser.add_argument("--out", type=Path, required=True, help="New diagnostic folder")
    args = parser.parse_args(argv)
    try:
        run(args)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
