"""Reconcile the 55 expansion examples against mounted Drive bytes and drive83.

This tool reads the source mount and writes only to motion429/expansion/sources.
A candidate is the prior research example. It has no implied adoption status.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile

import drive_motion as dm

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Art/_incoming"
OUT = ART / "motion429/expansion/sources"
COVERAGE = ART / "motion-study-20261226/coverage.csv"
CATALOG = ART / "astraArt18/fitting/drive83/motions.json"
MOUNT = Path("G:/我的雲端硬碟/project/cosmos_chimera_forge/characters/_motion_video_references")
BATCHES = Counter(S1=3, L1=1, M1=11, B1=6, S2=6, L2=9, M2=9, B2=6)
BATCHES["M1-alt"] = 4


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def dump(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_table(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def action(path):
    # Same suffix handling as drive_motion.js. Preserve left/right and angular variants.
    return re.sub(r"_(body|combined|skeleton)$", "", re.sub(r" \(\d+\)$", "", Path(path).stem))


def read_examples():
    with COVERAGE.open(encoding="utf-8-sig") as file:
        items = [x for x in csv.DictReader(file) if x["review_batch"]]
    examples = {x["action_id"]: x for x in items}
    require(len(examples) == len(items) == 55, "Research selection changed")
    require(Counter(x["review_batch"] for x in items) == BATCHES, "Unexpected batch sizes")
    require(all(x["embedded_all_three"] == "No" for x in items), "Unexpected embedded candidate")
    return examples


def verify_file(root, entry):
    path = entry["path"]
    outer, sep, member = path.partition(".zip/")
    file = outer + ".zip" if sep else path
    raw = (root / file).read_bytes()
    archive_hash = ""
    if sep:
        archive_hash = sha256(raw).hexdigest()
        with ZipFile(io.BytesIO(raw)) as container:
            require(container.namelist().count(member) == 1, path)
            raw = container.read(member)
    raw_hash = sha256(raw).hexdigest()
    names, payload = dm.convert(*(dm.glb(raw) if path.endswith(".glb") else dm.bvh(raw)))
    converted = sha256(payload).hexdigest()
    require(converted == entry["key"] and names == entry["bones"], f"Drive drift {path}")
    require((CATALOG.parent / "tracks" / (converted + ".bin")).read_bytes() == payload, path)
    require(len(payload) == 4 * entry["frames"] * (4 + 4 * len(names)), path)
    source_frames, animation_name = "", ""
    if path.endswith(".glb"):
        size = struct.unpack_from("<I", raw, 12)[0]
        glb = json.loads(raw[20:20+size])
        animation = glb["animations"][0]
        animation_name = animation.get("name", "")
        source_frames = max(glb["accessors"][s["input"]]["count"] for s in animation["samplers"])
    else:
        source_frames = int(re.search(rb"Frames:\s*(\d+)", raw).group(1))
    return dict(clip=action(path), path=path, raw_sha256=raw_hash,
                raw_bytes=len(raw), zip_sha256=archive_hash, track_sha256=converted,
                samples=entry["frames"], duration_s=entry["duration"], mapped_bones=len(names),
                animation_name=animation_name, max_source_keys=source_frames)


def inspect(root):
    examples = read_examples()
    catalog = json.loads(CATALOG.read_bytes())["clips"]
    selected = [r for r in catalog if action(r["path"]) in examples]
    require(len({r["path"] for r in selected}) == len(selected), "Duplicate reference path")
    with ThreadPoolExecutor(4) as workers:
        rows = list(workers.map(lambda r: verify_file(root, r), selected))
    return examples, catalog, rows


def evidence(root, rows):
    receipts = {}

    def load(path):
        path = Path(path)
        relative = path.relative_to(root).as_posix()
        if relative not in receipts:
            raw = path.read_bytes()
            receipts[relative] = dict(sha256=sha256(raw).hexdigest(), data=json.loads(raw))
        return relative, receipts[relative]["data"]

    registry, metadata = load(root / "archived_skeleton_sources_registry_b34.json")
    audit_file, audit = load(root / "v5_0_unified_62b/v5_0_phase2_m2m_audit_report.json")
    docs = {}
    for batch in (37, 48, 51, 53, 54, 55, 56, 57, 59):
        filename, = root.glob(f"Batch{batch}_*/Batch{batch}_manifest*.json")
        docs[batch] = load(filename)
    for row in rows:
        clip, path = row["clip"], row["path"]
        batch = re.search(r"batch(\d+)", path, flags=re.I)
        sample_count = ""
        status = "same_id_record"
        if ".zip/" in path:
            zip_path = path.partition(".zip/")[0] + ".zip"
            key = "chr_walk_bwd/chr_walk_bwd_motion.json"
            with ZipFile(root / zip_path) as archive:
                doc = json.loads(archive.read(key))
            require(doc["clip_id"] == clip, path)
            receipt = zip_path + "/" + key
            source, license_label = doc["pipeline"], ""
            status = "archive_pipeline_only"
            sample_count = doc["frames"]
            family = "walk_v40"
        else:
            num = int(batch.group(1))
            family = f"batch_{num}"
            if num <= 34:
                item, = [r for r in metadata if r["action_id"] == clip and r["batch"] == f"Batch {num}"]
                receipt = registry
                source = item["dataset"] + " / " + item["source_file"]
                license_label = item["license"]
            else:
                receipt, doc = docs[num]
                if clip == "chr_fish_catch":
                    item, = [r for r in doc["held_for_review"] if r["fn"] == "fishing-catch.glb"]
                    require(item["cid"] == "chr_fish_wait" and clip + ".glb" in docs[51][1]["bonus_actions_archived"], clip)
                    receipt += " | " + docs[51][0] + " | " + audit_file
                    source = "Mesh2Motion fishing-catch.glb (listed under chr_fish_wait)"
                    status = "alias_unresolved"
                else:
                    item, = [r for r in doc.get("clips", doc.get("passed_clips", [])) if r["action_id"] == clip]
                    source = item.get("source") or doc["source_repository"] + " / " + item["source_file"]
                license_label = item.get("license") or doc["license"]
                sample_count = item.get("frames", item.get("nf", ""))
                if path.startswith("Batch") and item.get("size_bytes"):
                    require(item["size_bytes"] == row["raw_bytes"], path)
                if path.startswith("v5") and "_M2M_" in path:
                    review = [r for r in audit["records"] if r["clip_id"] == clip and r["batch"] == f"b{num}"]
                    if review:
                        require(review[0]["frames_30fps"] == row["samples"], path)
                        if audit_file not in receipt:
                            receipt += " | " + audit_file
        row.update(source_family=family, source_record=source, license_record=license_label,
                   source_status=status, evidence=receipt, manifest_frames=sample_count)
    return receipts


def summarize(examples, catalog, rows):
    by_track, by_raw = defaultdict(set), defaultdict(list)
    for take in catalog:
        by_track[take["key"]].add(action(take["path"]))
    for row in rows:
        by_raw[row["raw_sha256"]].append(row["path"])
    for row in rows:
        row.update(shared_clip_ids="|".join(sorted(by_track[row["track_sha256"]] - {row["clip"]})),
                   identical_files="|".join(p for p in by_raw[row["raw_sha256"]] if p != row["path"]),
                   selected=row["path"] == examples[row["clip"]]["example_reference_path"])
    candidates = []
    for name, research in examples.items():
        group = [row for row in rows if row["clip"] == name]
        example, = [r for r in group if r["selected"]]
        require(len(group) == int(research["reference_entries"]), name)
        require(example["track_sha256"] == research["converted_track_sha256"], name)
        require(example["samples"] == int(research["example_samples"]), name)
        require(abs(example["duration_s"] - float(research["example_seconds"])) < 0.0001, name)
        alternatives = sorted({r["source_family"] for r in group} - {example["source_family"]})
        parent, = [r for r in group if r["path"].startswith("Batch")] if example["path"].startswith("v5") else [example]
        turn = re.fullmatch("chr_turn(90|180)_([lr])", name)
        inverse = re.fullmatch("chr_turn_(left|right)_(90|180)", name)
        peer = ""
        if turn:
            peer = f"chr_turn_{'left' if turn[2] == 'l' else 'right'}_{turn[1]}"
        if inverse:
            peer = f"chr_turn{inverse[2]}_{inverse[1][0]}"
        if peer:
            require(peer in examples and examples[peer]["converted_track_sha256"] != example["track_sha256"], peer)
        candidates.append(dict(clip=name, batch=research["review_batch"], reference_count=len(group),
            unique_conversions=len({r["track_sha256"] for r in group}),
            unique_raw_files=len({r["raw_sha256"] for r in group}),
            selected_path=example["path"], selected_raw_sha256=example["raw_sha256"],
            selected_track_sha256=example["track_sha256"], source_record=example["source_record"],
            license_record=example["license_record"], source_status=example["source_status"],
            alternative_count=len(alternatives), shared_clip_ids=example["shared_clip_ids"],
            alternative_families="|".join(alternatives), turn_peer=peer,
            earliest_drive_path=parent["path"], earliest_drive_sha256=parent["raw_sha256"],
            evidence=example["evidence"], selected_samples=example["samples"], duration_s=example["duration_s"]))
    return candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--references", type=Path, default=MOUNT)
    root = parser.parse_args().references.resolve(strict=True)
    OUT.mkdir(parents=True, exist_ok=True)
    examples, catalog, rows = inspect(root)
    dump("verified_files.json", rows)
    receipts = evidence(root, rows)
    candidates = summarize(examples, catalog, rows)
    summary = dict(candidates=len(candidates), batches=BATCHES, files_reconverted=len(rows),
        unique_raw_sha256=len({r["raw_sha256"] for r in rows}),
        unique_conversions=len({r["track_sha256"] for r in rows}),
        statuses=Counter(c["source_status"] for c in candidates),
        license_statements=Counter(c["license_record"] for c in candidates),
        duplicate_copies=sorted({r["clip"] for r in rows if r["identical_files"]}),
        shared_tracks={c["clip"]:c["shared_clip_ids"] for c in candidates if c["shared_clip_ids"]},
        alternatives={c["clip"]:c["alternative_families"] for c in candidates if c["alternative_count"]},
        coverage_sha256=sha256(COVERAGE.read_bytes()).hexdigest(),
        catalog_sha256=sha256(CATALOG.read_bytes()).hexdigest(),
        converter_sha256=sha256(Path(dm.__file__).read_bytes()).hexdigest(),
        limits=["Source hashes identify stored Drive files or ZIP members. Some upstream takes are named only.",
                "License statements were transcribed from records. Release rights have not been cleared.",
                "Alternate families count same-ID batch paths, excluding output formats and copy numbers.",
                "Identical track digests compare converted buffers, with no claim of game selection."])
    dump("evidence.json", receipts)
    dump("summary.json", summary)
    write_table("takes.csv", rows)
    write_table("candidates.csv", candidates)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
