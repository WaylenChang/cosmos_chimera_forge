"""Audit one parsed GLB's character-viewer wardrobe without reading binary data.

profile is an optional requirements subset, for example
{"slots": {"shirt": {"physics": "skinned"},
           "badge": {"owner": "shirt", "socket": "Socket_Chest", "physics": "rigid"}},
 "masks": {"Body": "shirt"}, "hair_slot": "hair"}.
Compare facts["lod_signature"] only on structurally valid documents for the same
character. Mesh indices and LOD-specific morph channels are intentionally local.
facts["shared_indices"] identifies variants to check separately for triangulation.
Different POSITION accessors alone do not establish a geometry defect.
"""
from collections import Counter


PHYSICS = ("skinned", "cloth", "hair", "rigid", "pendant")


def _name(value):
    return isinstance(value, str) and bool(value.strip())


def _index(value, sequence):
    return type(value) is int and 0 <= value < len(sequence)


def _mesh_info(mesh, where, skinned, errors):
    primitives = mesh.get("primitives")
    if not isinstance(primitives, list) or not primitives:
        errors.append(f"{where}: missing mesh primitives")
        return None
    extras = mesh.get("extras")
    names = extras.get("targetNames") if isinstance(extras, dict) else None
    if names is not None and (not isinstance(names, list) or not all(map(_name, names))):
        errors.append(f"{where}: invalid targetNames")
        return None
    counts = set()
    required = ("POSITION", "JOINTS_0", "WEIGHTS_0") if skinned else ("POSITION",)
    for i, primitive in enumerate(primitives):
        if not isinstance(primitive, dict):
            errors.append(f"{where}: invalid primitive {i}")
            continue
        attrs = primitive.get("attributes")
        if not isinstance(attrs, dict):
            errors.append(f"{where}: missing attributes on primitive {i}")
            continue
        for key in required:
            if type(attrs.get(key)) is not int or attrs[key] < 0:
                errors.append(f"{where}: missing or invalid {key} on primitive {i}")
        if not skinned and ("JOINTS_0" in attrs or "WEIGHTS_0" in attrs):
            errors.append(f"{where}: skin attributes without skin on primitive {i}")
        targets = primitive.get("targets", [])
        if not isinstance(targets, list) or not all(isinstance(t, dict) for t in targets):
            errors.append(f"{where}: invalid morph targets on primitive {i}")
            continue
        counts.add(len(targets))
    if len(counts) != 1 or (names is not None and len(names) not in counts):
        errors.append(f"{where}: inconsistent morph target counts")
        return None
    return len(primitives), counts.pop(), names or []


def _pair(meshes, pair, name, skinned, mask, errors, warnings):
    if not isinstance(pair, list) or len(pair) != 2 or not all(
        _index(i, meshes) and isinstance(meshes[i], dict) for i in pair
    ):
        errors.append(f"{name}: invalid {'covered/uncoveredMesh' if mask else 'wardrobeMeshes'} indices")
        return None
    if pair[0] == pair[1]:
        errors.append(f"{name}: both mesh references are identical")
    base, other = (_mesh_info(meshes[i], f"{name} mesh {i}", skinned, errors) for i in pair)
    if not base or not other:
        return None
    if base[1] != other[1]:
        errors.append(f"{name}: morph target count differs between meshes")
    if base[2] != other[2]:
        errors.append(f"{name}: targetNames differ between meshes")
    elif base[1] and not base[2]:
        warnings.append(f"{name}: morph target order cannot be checked without targetNames")
    # The viewer can hide surplus original garment pieces, but cannot create
    # new primitive slots, nor hide a missing uncovered skin piece.
    if other[0] > base[0] or (mask and other[0] != base[0]):
        errors.append(f"{name}: incompatible primitive counts {base[0]} -> {other[0]}")
    elif other[0] < base[0]:
        warnings.append(f"{name}: alternate hides primitives ({base[0]} -> {other[0]})")
    return [base[0], other[0]]


def _shared_indices(meshes, pair, name):
    def indexed(mesh):
        for i, primitive in enumerate(mesh["primitives"]):
            if not isinstance(primitive, dict) or not isinstance(primitive.get("attributes"), dict):
                continue
            idx, pos = primitive.get("indices"), primitive["attributes"].get("POSITION")
            if type(idx) is int and idx >= 0 and type(pos) is int and pos >= 0:
                yield i, idx, pos

    # A variant can drop or reorder primitives. Match by accessor, not slot.
    for i, idx, pos in indexed(meshes[pair[0]]):
        for j, other_idx, other_pos in indexed(meshes[pair[1]]):
            if idx == other_idx and pos != other_pos:
                yield dict(node=name, meshes=list(pair), primitives=[i, j],
                           indices=idx, positions=[pos, other_pos])


def _dependencies(slots, owners, masks, errors, warnings):
    for slot, owner in owners.items():
        if owner not in slots:
            errors.append(f"{slot}: unknown wardrobeOwnerSlot {owner}")
        elif owner in owners:
            warnings.append(f"{slot}: viewer only resolves direct owners")
    seen = set()
    for slot in owners:
        path = {}
        while slot in owners and slot not in seen:
            if slot in path:
                cycle = list(path)[path[slot]:] + [slot]
                errors.append("wardrobeOwnerSlot cycle: " + " -> ".join(cycle))
                break
            path[slot] = len(path)
            slot = owners[slot]
        seen.update(path)
    for name, slot in masks.items():
        if slot not in slots:
            errors.append(f"{name}: unknown coveredBySlot {slot}")
        elif slot in owners:
            warnings.append(f"{name}: check mask visibility when owner of {slot} is off")


def _requirements(profile, facts, names, errors):
    slots, owners = facts["slots"], facts["owners"]
    for key in sorted(profile.keys() - {"slots", "masks", "hair_slot"}):
        errors.append(f"unknown wardrobe profile key {key}")
    for field in ("slots", "masks"):
        if not isinstance(profile.get(field, {}), dict):
            errors.append(f"profile.{field} must be an object")
            return
    for slot, spec in profile.get("slots", {}).items():
        if not _name(slot) or not isinstance(spec, dict):
            errors.append(f"invalid profile slot {slot}")
            continue
        for key in sorted(spec.keys() - {"owner", "socket", "physics"}):
            errors.append(f"{slot}: unknown slot profile key {key}")
        if slot not in slots:
            errors.append(f"missing required wardrobe slot {slot}")
        if "owner" in spec and (not _name(spec["owner"]) or spec["owner"] != owners.get(slot)):
            errors.append(f"{slot}: expected owner {spec['owner']}")
        if "socket" in spec:
            socket = spec["socket"]
            if not _name(socket) or names[socket] != 1:
                errors.append(f"{slot}: missing or ambiguous socket {socket}")
            else:
                facts["sockets"].add(socket)
        if "physics" in spec:
            physics = spec["physics"]
            if physics not in PHYSICS:
                errors.append(f"{slot}: unknown physics type {physics}")
                continue
            facts["physics"][slot] = physics
            if physics == "skinned":
                for name in slots.get(slot, []):
                    if not facts["skinned"][name]:
                        errors.append(f"{name}: skinned slot requires a skin")
    for name, slot in profile.get("masks", {}).items():
        if not _name(slot) or facts["masks"].get(name) != slot:
            errors.append(f"{name}: expected coveredBySlot {slot}")
    if "hair_slot" in profile:
        slot = profile["hair_slot"]
        if not _name(slot) or not set(slots.get(slot, [])).intersection(facts["hair"]):
            errors.append(f"hair_slot {slot} has no swappable hair layer")


def audit_wardrobe(doc: dict, profile: dict) -> dict:
    """Check structure only. Physics declarations are not measured behavior."""
    errors, warnings = [], []
    facts = dict(slots={}, owners={}, masks={}, hair=[], sockets=set(), physics={},
                 defaults={}, primitives={}, skinned={}, shared_indices=[],
                 unverified=["geometry", "socket_binding", "physics", "runtime_switching"])
    result = dict(errors=errors, warnings=warnings, facts=facts)
    if not isinstance(profile, dict):
        errors.append("wardrobe profile must be an object")
        profile = {}
    if not isinstance(doc, dict):
        errors.append("GLB JSON must be an object")
        doc = {}

    def array(key):
        value = doc.get(key, [])
        if not isinstance(value, list):
            errors.append(f"GLB {key} must be an array")
            return []
        return value

    nodes, meshes, skins = array("nodes"), array("meshes"), array("skins")
    names = Counter(n["name"] for n in nodes if isinstance(n, dict) and _name(n.get("name")))
    facts["sockets"].update(name for name in names if name.startswith("Socket_"))
    owners = {}
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{i}] must be an object")
            continue
        extra = node.get("extras")
        if not isinstance(extra, dict):
            continue
        mask = "coveredBySlot" in extra or "uncoveredMesh" in extra
        # Fixed skin and hair in existing exports carry [mesh, mesh] without a slot.
        pair = extra.get("wardrobeMeshes")
        fixed = (_index(node.get("mesh"), meshes) and pair == [node["mesh"]] * 2
                 and all(type(idx) is int for idx in pair))
        garment = ("wardrobeSlot" in extra or "wardrobeOwnerSlot" in extra
                   or ("wardrobeMeshes" in extra and not fixed))
        hair = extra.get("reviewLayer") == "hair" and ("mesh" in node or garment)
        if not (garment or mask or hair):
            continue
        name = node.get("name")
        if not _name(name) or names[name] != 1:
            errors.append(f"nodes[{i}]: missing or ambiguous wardrobe node name {name}")
            continue
        if hair:
            facts["hair"].append(name)
        if not garment and not mask:
            continue
        if mask and garment:
            errors.append(f"{name}: mask overrides wardrobe slot in viewer")
            continue
        hidden = garment and extra.get("wardrobeDefault") == "off" and "mesh" not in node
        skin = extra.get("wardrobeSkin", node.get("skin")) if hidden else node.get("skin")
        skinned = skin is not None
        if not skinned and ("skin" in node or (hidden and "wardrobeSkin" in extra)):
            errors.append(f"{name}: null skin index")
        elif skinned and (not _index(skin, skins) or not isinstance(skins[skin], dict)):
            errors.append(f"{name}: invalid skin index")
        elif skinned:
            joints = skins[skin].get("joints")
            if not isinstance(joints, list) or not joints or not all(_index(j, nodes) for j in joints):
                errors.append(f"{name}: invalid skin joints")
        facts["skinned"][name] = skinned
        if mask:
            slot = extra.get("coveredBySlot")
            if not _name(slot):
                errors.append(f"{name}: invalid coveredBySlot")
                continue
            facts["masks"][name] = slot
            pair = [node.get("mesh"), extra.get("uncoveredMesh")]
        else:
            slot = extra.get("wardrobeSlot")
            if not _name(slot):
                errors.append(f"{name}: invalid wardrobeSlot")
                continue
            facts["slots"].setdefault(slot, []).append(name)
            owner = extra.get("wardrobeOwnerSlot")
            if "wardrobeOwnerSlot" in extra and not _name(owner):
                errors.append(f"{name}: invalid wardrobeOwnerSlot")
            elif owners.setdefault(slot, owner) != owner:
                errors.append(f"{slot}: inconsistent wardrobeOwnerSlot")
            default = extra.get("wardrobeDefault", "original")
            if default not in ("original", "off"):
                errors.append(f"{name}: invalid wardrobeDefault")
            elif facts["defaults"].setdefault(slot, default) != default:
                errors.append(f"{slot}: inconsistent wardrobeDefault")
            if not hidden and not _index(node.get("mesh"), meshes):
                errors.append(f"{name}: missing or invalid node mesh")
            elif not hidden and isinstance(pair, list) and pair and node["mesh"] != pair[0]:
                errors.append(f"{name}: node mesh must be the original wardrobe mesh")
        facts["primitives"][name] = _pair(meshes, pair, name, skinned, mask, errors, warnings)
        if garment and facts["primitives"][name] and pair[0] != pair[1]:
            facts["shared_indices"].extend(_shared_indices(meshes, pair, name))
    facts["owners"] = {s: owner for s, owner in owners.items() if owner}
    if not facts["slots"]:
        warnings.append("No wardrobe slots found; switching unavailable")
    _dependencies(facts["slots"], facts["owners"], facts["masks"], errors, warnings)
    _requirements(profile, facts, names, errors)
    for parts in facts["slots"].values():
        parts.sort()
    facts["hair"].sort()
    facts["sockets"] = sorted(facts["sockets"])
    facts["lod_signature"] = {k: facts[k] for k in (
        "slots", "owners", "masks", "hair", "sockets", "defaults", "primitives", "skinned")}
    return result
