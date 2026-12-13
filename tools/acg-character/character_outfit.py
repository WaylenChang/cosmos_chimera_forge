"""Create a reversible, independent wardrobe GLB. No binary chunk is re-encoded.

Profile: {"outfit_defaults":{"shirt":"alternate","cap":"off"}}.
Choices always refer to the source styles. Omitted slots retain their state.
The viewer calls the new base "original". extras.outfitVariant records the
translation and the viewer choices for restoring the authored outfit. Existing
viewer preferences can override defaults. No physics or visible fit is tested.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

from character_profile import parse
from character_wardrobe import audit_wardrobe


MARKER = "outfitVariant"
STYLES = ("original", "alternate", "off")
NODE_KEYS = ("mesh", "skin")
EXTRA_KEYS = ("wardrobeMeshes", "wardrobeDefault", "wardrobeSkin")


def _state(node):
    return {**{k: node[k] for k in NODE_KEYS if k in node},
            **{k: node["extras"][k] for k in EXTRA_KEYS if k in node["extras"]}}


def _restore(node, state):
    if not isinstance(state, dict) or state.keys() - set(NODE_KEYS + EXTRA_KEYS):
        raise ValueError("invalid saved outfit fields")
    for keys, obj in ((NODE_KEYS, node), (EXTRA_KEYS, node["extras"])):
        for k in keys:
            if k in state:
                obj[k] = state[k]
            else:
                obj.pop(k, None)


def _checksum(nodes, record):
    # Detect stale mappings after an external node edit or reordering.
    values = [(i, n["name"], n["extras"]["wardrobeSlot"], _state(n)) for i, n in nodes.items()]
    data = json.dumps([values, record], sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()


def _audit(doc, requirements):
    check = audit_wardrobe(doc, requirements)
    if check["errors"]:
        raise ValueError("; ".join(check["errors"]))
    return check


def _base(doc):
    # Only the changed nodes need copies. Large meshes and animations are read-only.
    nodes = list(doc.get("nodes", []))
    clothes = {}
    for i, node in enumerate(nodes):
        e = node.get("extras")
        if isinstance(e, dict) and e.get("wardrobeSlot"):
            clothes[str(i)] = nodes[i] = {**node, "extras": dict(e)}
    base = {**doc, "nodes": nodes}
    extra = doc.get("extras", {})
    if not isinstance(extra, dict):
        raise ValueError("root extras must be an object to store outfit mapping")
    if MARKER not in extra:
        return base, clothes, {}
    saved = extra[MARKER]
    if not isinstance(saved, dict) or saved.get("version") != 1:
        raise ValueError("unsupported outfitVariant version")
    record = dict(saved)
    if record.pop("checksum", None) != _checksum(clothes, record):
        raise ValueError("stale outfitVariant mapping")
    for i, node in clothes.items():
        _restore(node, record["source_nodes"][i])
    retained = {key: value for key, value in extra.items() if key != MARKER}
    if record["had_extras"] or retained:
        base["extras"] = retained
    else:
        base.pop("extras")
    return base, clothes, record["defaults"]


def _choices(facts, prior, requested):
    owners = facts["owners"]
    choices = dict(prior or facts["defaults"])
    for slot, style in requested.items():
        if slot not in choices or style not in STYLES:
            raise ValueError(f"invalid outfit_defaults choice {slot}={style}")
    # The viewer propagates a change to direct children only.
    if any(owner in owners for owner in owners.values()):
        raise ValueError("nested owners cannot be restored reliably by the viewer")
    for slot, owner in owners.items():
        if owner in requested:
            choices[slot] = requested[owner]
    choices.update(requested)
    for slot, owner in owners.items():
        if choices[owner] == "off" and choices[slot] != "off":
            raise ValueError(f"{slot} cannot be worn without {owner}")
    for name, slot in facts["masks"].items():
        if choices[slot] == "off":
            raise ValueError(f"{slot}: off would break covered/uncovered restoration for {name}")
    return choices


def _set_style(index, node, style, facts, animated):
    e = node["extras"]
    name = node["name"]
    if style == "off":
        if int(index) in animated or "weights" in node:
            raise ValueError(f"{name}: off would detach morph weights from their mesh")
        if "skin" in node:
            e["wardrobeSkin"] = node.pop("skin")
        e["wardrobeDefault"] = "off"
        node.pop("mesh", None)
        return
    if style == "alternate":
        a, b = facts["primitives"][name]
        if a != b:
            raise ValueError(f"{name}: cannot reverse unequal primitive counts {a} and {b}")
        e["wardrobeMeshes"] = e["wardrobeMeshes"][::-1]
    if "mesh" not in node and "wardrobeSkin" in e:
        node["skin"] = e.pop("wardrobeSkin")
    node["mesh"] = e["wardrobeMeshes"][0]
    e.pop("wardrobeDefault", None)


def apply_outfit(doc: dict, profile: dict) -> tuple[dict, dict]:
    """Return a new document and a small JSON receipt. Keep the input unchanged."""
    requested = profile.get("outfit_defaults")
    if not isinstance(requested, dict):
        raise ValueError("expected top-level outfit_defaults object")
    requirements = profile.get("wardrobe", {})
    _audit(doc, requirements)
    result, nodes, prior = _base(doc)
    check = _audit(result, requirements)
    facts = check["facts"]
    choices = _choices(facts, prior, requested)
    animated = {c["target"].get("node") for a in doc.get("animations", [])
                for c in a["channels"] if c["target"]["path"] == "weights"}
    original = {i: _state(n) for i, n in nodes.items()}
    for i, node in nodes.items():
        slot = node["extras"]["wardrobeSlot"]
        if choices[slot] != facts["defaults"][slot]:
            _set_style(i, node, choices[slot], facts, animated)

    translation = {slot: dict(zip(STYLES, ("alternate", "original", "off")
                                   if style == "alternate" else STYLES))
                   for slot, style in choices.items()}
    # UI owner changes cascade. Restore dependent choices last.
    order = sorted(choices, key=lambda slot: slot in facts["owners"])
    reset = {slot: translation[slot][facts["defaults"][slot]] for slot in order}
    receipt = dict(defaults=choices, viewer_to_source=translation, reset_to_source=reset,
                   source_defaults=facts["defaults"], warnings=check["warnings"],
                   unverified=facts["unverified"])
    if choices != facts["defaults"]:
        record = dict(version=1, had_extras="extras" in result, source_nodes=original,
                      defaults=choices, viewer_to_source=translation, reset_to_source=reset)
        record["checksum"] = _checksum(nodes, record)
        result["extras"] = {**result.get("extras", {}), MARKER: record}
    _audit(result, requirements)
    return result, receipt


def _read(stream):
    size = stream.seek(0, 2)
    stream.seek(0)
    head = stream.read(20)
    if len(head) != 20:
        raise ValueError("truncated GLB")
    magic, version, total, length, kind = struct.unpack("<4sIII4s", head)
    if (magic, version, total, kind) != (b"glTF", 2, size, b"JSON") or length % 4 or length > size - 20:
        raise ValueError("invalid GLB header")
    doc = parse(stream.read(length))
    if doc.get("asset", {}).get("version") != "2.0":
        raise ValueError("expected glTF 2.0")
    tail = stream.tell()
    while stream.tell() < size:
        chunk = stream.read(8)
        if len(chunk) != 8:
            raise ValueError("truncated GLB chunk")
        count, kind = struct.unpack("<I4s", chunk)
        if count % 4 or count > size - stream.tell() or kind == b"JSON":
            raise ValueError("invalid GLB chunk")
        stream.seek(count, 1)
    stream.seek(tail)
    return doc, size - tail


def generate(source: Path, profile: Path, out: Path) -> dict:
    settings = parse(profile.read_bytes())
    with source.open("rb") as stream:
        doc, tail_len = _read(stream)
        if source.resolve().parent != out.resolve().parent:
            for item in doc.get("buffers", []) + doc.get("images", []):
                if "uri" in item and not item["uri"].startswith("data:"):
                    raise ValueError("external resources require the same output folder")
        result, receipt = apply_outfit(doc, settings)
        payload = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
        payload += b" " * (-len(payload) % 4)
        size = 20 + len(payload) + tail_len
        if size >= 2**32:
            raise ValueError("result exceeds GLB size limit")
        header = struct.pack("<4sIII4s", b"glTF", 2, size, len(payload), b"JSON")
        out.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        target = out.open("xb")
        try:
            with target:
                target.write(header)
                target.write(payload)
                while block := stream.read(1024 * 1024):
                    digest.update(block)
                    target.write(block)
                if target.tell() != size:
                    raise ValueError("source changed during copy")
        except BaseException:
            out.unlink(missing_ok=True)
            raise
    return {**receipt, "output": str(out), "tail_sha256": digest.hexdigest()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "profile", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = generate(args.source, args.profile, args.out)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    json.dump(report, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
