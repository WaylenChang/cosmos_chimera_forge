"""Audit facial interfaces in one parsed glTF JSON document, without loading buffers.

Profile keys:
    mode: "standard" (default) or "simplified".
    nodes: semantic role -> exact mesh node name, overriding DEFAULT_NODES.
    aliases: canonical control -> exact targetNames entry, shared by all parts.
    hair: [{"node": "Hair", "roots": ["Head"]}, ...], all roots required.

Compare facts["signature"] between valid reports for semantic LOD compatibility.
Use facts["parts"][role]["indices"] for per-mesh target ordering. A common
signature does not imply matching topology or functioning animation.
"""

from collections import defaultdict


VISEMES = tuple("Viseme_" + value for value in ("A", "I", "U", "E", "O", "MBP"))
EMOTIONS = ("Smile", "Surprise", "Angry", "Sad")
ORAL = VISEMES + EMOTIONS
CONTROLS = ORAL + ("Blink", "Wink_L", "Wink_R")
DEFAULT_NODES = {
    "head": "Head", "eye_l": "Eye globe L", "eye_r": "Eye globe R",
    "brow_l": "Brow L", "brow_r": "Brow R", "teeth": "Upper teeth",
    "tongue": "Tongue", "mouth": "Mouth",
}
REQUIRED = {
    "standard": {
        "head": CONTROLS, "teeth": ORAL, "tongue": ORAL,
        "eye_l": EMOTIONS + ("Blink", "Wink_L"),
        "eye_r": EMOTIONS + ("Blink", "Wink_R"),
        "brow_l": EMOTIONS + ("Wink_L",), "brow_r": EMOTIONS + ("Wink_R",),
    },
    "simplified": {
        "head": ("Viseme_A",), "mouth": ("Viseme_A",),
        "eye_l": ("Blink",), "eye_r": ("Blink",),
    },
}


def _object(value):
    return value if isinstance(value, dict) else {}


def _array(value):
    return value if isinstance(value, list) else []


def _named(value):
    return isinstance(value, str) and bool(value.strip())


def _item(items, index):
    if type(index) is int and 0 <= index < len(items):
        return _object(items[index])
    return {}


def _overrides(profile, key, allowed, errors):
    value = profile.get(key, {})
    if not isinstance(value, dict):
        errors.append(f"face.{key} must be an object")
        return {}
    valid = {}
    for name, target in value.items():
        if name not in allowed or not _named(target):
            errors.append(f"face.{key}.{name} is unknown or has an empty mapping")
        else:
            valid[name] = target
    return valid


def _accessor(accessors, index, kind, components, count=None):
    acc = _item(accessors, index)
    n = acc.get("count")
    if (acc.get("type") == kind and acc.get("componentType") in components
            and type(n) is int and n > 0 and (count is None or count == n)):
        return n
    return 0


def _targets(role, mesh, expected, aliases, accessors, errors):
    names = _array(_object(mesh.get("extras")).get("targetNames"))
    if not names or not all(map(_named, names)) or len(set(names)) != len(names):
        errors.append(f"{role}: missing, empty or duplicate mesh.extras.targetNames")
        return {}
    primitives = _array(mesh.get("primitives"))
    if not primitives:
        errors.append(f"{role}: no primitives")
        return {}
    available = set()
    for index, primitive in enumerate(primitives):
        prim = _object(primitive)
        base = _object(prim.get("attributes")).get("POSITION")
        count = _accessor(accessors, base, "VEC3", (5126,))
        if not count:
            errors.append(f"{role}[{index}]: invalid base POSITION accessor")
            continue
        targets = _array(prim.get("targets"))
        if len(targets) != len(names):
            errors.append(f"{role}[{index}]: targets count differs from targetNames")
            continue
        for name, target in zip(names, targets):
            if "POSITION" not in _object(target):
                continue
            if _accessor(accessors, target["POSITION"], "VEC3", (5126,), count):
                available.add(name)
            else:
                errors.append(f"{role}[{index}]: invalid POSITION accessor for {name}")
    positions = {name: i for i, name in enumerate(names)}
    result = {}
    for control in expected:
        name = aliases.get(control, control)
        if name in available:
            result[control] = positions[name]
        else:
            errors.append(f"{role}: missing {control} POSITION target ({name})")
    return result


def _hair_roots(index, node, mesh, nodes, parents, skins, accessors, errors):
    """Resolve possible dependency paths. Only binary weights can prove attachment."""
    if "skin" in node:
        joints = _array(_item(skins, node["skin"]).get("joints"))
        if not joints or any(not _item(nodes, j) for j in joints):
            errors.append(f"hair[{index}]: invalid skin or joints")
            return "skin", set()
        for primitive in _array(mesh.get("primitives")):
            attrs = _object(_object(primitive).get("attributes"))
            n = _accessor(accessors, attrs.get("POSITION"), "VEC3", (5126,))
            if (not n or not _accessor(accessors, attrs.get("JOINTS_0"), "VEC4", (5121, 5123), n)
                    or not _accessor(accessors, attrs.get("WEIGHTS_0"), "VEC4", (5121, 5123, 5126), n)):
                errors.append(f"hair[{index}]: invalid skin attribute declarations")
                return "skin", set()
        return "skin", {nodes[j]["name"] for j in joints if _named(nodes[j].get("name"))}
    ancestors = set()
    current = index
    while current in parents:
        if current in ancestors or len(parents[current]) != 1:
            errors.append(f"hair[{index}]: cyclic or ambiguous ancestry")
            return "parent", set()
        current = parents[current][0]
        ancestors.add(current)
    return "parent", {nodes[j]["name"] for j in ancestors if _named(nodes[j].get("name"))}


def audit_face(doc: dict, profile: dict) -> dict:
    """Return JSON-safe structural findings, never an artistic or runtime verdict."""
    errors, warnings = [], []
    facts = {"scope": "json_structure_only", "parts": {}, "hair": {}}
    result = {"errors": errors, "warnings": warnings, "facts": facts}
    if not isinstance(doc, dict) or not isinstance(profile, dict):
        errors.append("doc and face profile must be objects")
        return result
    mode = profile.get("mode", "standard")
    if not isinstance(mode, str) or mode not in REQUIRED:
        errors.append("face.mode must be standard or simplified")
        return result
    facts["mode"] = mode
    required = REQUIRED[mode]
    roles = {**DEFAULT_NODES, **_overrides(profile, "nodes", required, errors)}
    aliases = _overrides(profile, "aliases", CONTROLS, errors)
    if len({aliases.get(c, c) for c in CONTROLS}) != len(CONTROLS):
        errors.append("face.aliases maps different controls to the same target")
    if len({roles[r] for r in required}) != len(required):
        errors.append("face.nodes must resolve each role to a distinct mesh node")
    if mode == "simplified":
        warnings.append("Simplified face only checks Viseme_A and Blink, not all 13 controls")
    nodes = _array(doc.get("nodes"))
    meshes = _array(doc.get("meshes"))
    accessors = _array(doc.get("accessors"))
    by_name, parents = defaultdict(list), defaultdict(list)
    for index, entry in enumerate(nodes):
        node = _object(entry)
        if "mesh" in node and _named(node.get("name")):
            by_name[node["name"]].append(index)
        for child in _array(node.get("children")):
            if type(child) is int:
                parents[child].append(index)

    def resolve(name):
        matches = by_name[name]
        if len(matches) != 1:
            errors.append(f"{name}: expected one mesh node, found {len(matches)}")
            return None
        index = matches[0]
        node = nodes[index]
        mesh = _item(meshes, node["mesh"])
        if not mesh or not _array(mesh.get("primitives")):
            errors.append(f"{name}: invalid mesh or missing primitives")
            return None
        return index, node, mesh

    animated = set()
    for animation in _array(doc.get("animations")):
        for channel in _array(_object(animation).get("channels")):
            target = _object(_object(channel).get("target"))
            if target.get("path") == "weights" and type(target.get("node")) is int:
                animated.add(target["node"])
    for role, expected in required.items():
        resolved = resolve(roles[role])
        if not resolved:
            continue
        index, node, mesh = resolved
        indices = _targets(role, mesh, expected, aliases, accessors, errors)
        count = len(_array(_object(mesh.get("extras")).get("targetNames")))
        for owner in (node, mesh):
            if "weights" in owner and len(_array(owner["weights"])) != count:
                errors.append(f"{role}: default weight count differs from targetNames")
        facts["parts"][role] = {"node": roles[role], "indices": indices,
                                "weight_channel_declared": index in animated}
    if not any(p["weight_channel_declared"] for p in facts["parts"].values()):
        warnings.append("No facial weights channels declared. External playback is unverified")

    hair = profile.get("hair", [])
    if not isinstance(hair, list):
        errors.append("face.hair must be an array")
    if not hair:
        warnings.append("No hair dependencies configured")
    for entry in _array(hair):
        name, roots = _object(entry).get("node"), _object(entry).get("roots")
        if (not _named(name) or not _array(roots) or not all(map(_named, roots))
                or len(set(roots)) != len(roots)):
            errors.append("Each face.hair entry needs a node and distinct named roots")
            continue
        if name in facts["hair"] or name in (roles[r] for r in required):
            errors.append(f"{name}: duplicate hair or face node")
            continue
        resolved = resolve(name)
        if not resolved:
            continue
        kind, found = _hair_roots(*resolved, nodes, parents, _array(doc.get("skins")), accessors, errors)
        missing = sorted(set(roots) - found)
        if missing:
            errors.append(f"{name}: missing hair dependencies {missing}")
        facts["hair"][name] = {"binding": kind, "roots": sorted(found.intersection(roots))}
    facts["signature"] = {
        "mode": mode,
        "controls": {role: sorted(p["indices"]) for role, p in facts["parts"].items()},
        "hair": facts["hair"].copy(),
    }
    warnings.append("JSON only. Deltas, hair attachment, eye and mouth fit, and playback need separate verification")
    return result
