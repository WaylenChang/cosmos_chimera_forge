"""Inspect one glTF JSON document. No binary accessors or motion are evaluated."""
import re
from collections import defaultdict


CORE_PARENTS = {
    "Root": None, "Hips": "Root", "Spine": "Hips", "Chest": "Spine",
    "Neck": "Chest", "Head": "Neck",
}
DEFAULT_ALIASES = {}
for side in ("Left", "Right"):
    CORE_PARENTS.update({
        side + "Shoulder": "Chest", side + "UpperArm": side + "Shoulder",
        side + "LowerArm": side + "UpperArm", side + "Hand": side + "LowerArm",
        side + "UpperLeg": "Hips", side + "LowerLeg": side + "UpperLeg",
        side + "Foot": side + "LowerLeg", side + "Toes": side + "Foot",
    })
    for canonical, shared in (("UpperArm", "Arm"), ("LowerArm", "ForeArm"),
                              ("UpperLeg", "UpLeg"), ("LowerLeg", "Leg")):
        DEFAULT_ALIASES[side + canonical] = [side + canonical, side + shared]

DEFAULT_CLIPS = ["chr_idle", "chr_walk", "chr_run", "chr_jump"]
DEFAULT_PATTERNS = {
    "hair": r"hair|fringe|templewisp|髮",
    "cloth": r"skirt|cloth|hem|sleeve|drape|waistflex|裙|衣襬",
    "accessory": r"ribbon|pendant|lanyard|waisttag|cup(?:pivot|hanger)|bow_tail|飾",
}
LIMIT = "僅檢查 GLB 結構。無法確認人體動力學、足底接地、次級動態效果或碰撞，須另做逐幀與 1× 回放驗收。"


def _names(values, field):
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"{field} 必須是非空字串的陣列")
    if len(values) != len(set(values)):
        raise ValueError(f"{field} 有重複項")
    return values


def _settings(profile):
    if not isinstance(profile, dict):
        raise ValueError("rig 必須是物件")
    aliases = profile.get("aliases", {})
    overrides = profile.get("secondary_patterns", {})
    if not isinstance(aliases, dict) or not isinstance(overrides, dict):
        raise ValueError("aliases、secondary_patterns 必須是物件")
    if set(aliases) - CORE_PARENTS.keys():
        raise ValueError(f"aliases 未知骨名 {sorted(set(aliases) - CORE_PARENTS.keys())}")
    choices = {}
    for key in CORE_PARENTS:
        value = aliases.get(key, DEFAULT_ALIASES.get(key, [key]))
        choices[key] = _names([value] if isinstance(value, str) else value, key)
        if not choices[key]:
            raise ValueError(f"{key} 無候選骨名")
    patterns = {}
    for key, expr in {**DEFAULT_PATTERNS, **overrides}.items():
        if not key.strip() or not isinstance(expr, str) or not expr.strip():
            raise ValueError("secondary_patterns 需要分類名與正則字串")
        patterns[key] = re.compile(expr, re.IGNORECASE)
        if patterns[key].search(""):
            raise ValueError(f"secondary_patterns.{key} 不可匹配空字串")
    required = _names(profile.get("required_secondary", []), "required_secondary")
    if set(required) - patterns.keys():
        raise ValueError("required_secondary 含未設定的分類")
    return choices, patterns, required, _names(profile.get("required_clips", DEFAULT_CLIPS), "required_clips")


def _objects(doc, key):
    rows = doc.get(key, [])
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"{key} 必須是物件陣列")
    return rows


def _parents(nodes):
    parent = {}
    for i, node in enumerate(nodes):
        children = node.get("children", [])
        if not isinstance(children, list):
            raise ValueError(f"nodes[{i}].children 必須是陣列")
        for child in children:
            if type(child) is not int or not 0 <= child < len(nodes):
                raise ValueError(f"nodes[{i}] 子節點索引無效")
            if child in parent:
                raise ValueError(f"節點 {child} 有重複或多重父節點")
            parent[child] = i
    done = set()
    for i in parent:
        seen = set()
        while i in parent and i not in done:
            if i in seen:
                raise ValueError(f"節點 {i} 階層循環")
            seen.add(i)
            i = parent[i]
        done.update(seen)
    return parent


def _resolve(nodes, joints, choices, errors):
    by_name = defaultdict(list)
    for i in sorted(joints):
        name = nodes[i].get("name")
        if isinstance(name, str):
            by_name[name].append(i)
    resolved = {}
    for key, options in choices.items():
        matches = [index for option in options for index in by_name[option]]
        if not matches:
            errors.append(f"缺少蒙皮骨 {key}（{' / '.join(options)}）")
        elif len(matches) > 1:
            errors.append(f"蒙皮骨 {key} 名稱不唯一 {matches}")
        elif matches[0] in resolved:
            errors.append(f"{key} 和 {resolved[matches[0]]} 指向同一蒙皮骨")
        else:
            resolved[matches[0]] = key
    parent = _parents(nodes)
    for i, key in resolved.items():
        ancestor = parent.get(i)
        while ancestor is not None and ancestor not in resolved:
            ancestor = parent.get(ancestor)
        if resolved.get(ancestor) != CORE_PARENTS[key]:
            errors.append(f"{key} 最近核心父骨應為 {CORE_PARENTS[key]}，實為 {resolved.get(ancestor)}")
    return resolved


def _tracks(doc, nodes, resolved, errors):
    clips = set()
    covered = set()
    transforms = defaultdict(set)
    weights = defaultdict(set)
    for i, animation in enumerate(_objects(doc, "animations")):
        name = animation.get("name")
        if not isinstance(name, str) or not name.strip():
            continue
        if name in clips:
            errors.append(f"重複片段 {name}")
        clips.add(name)
        for channel in _objects(animation, "channels"):
            target = channel.get("target")
            if not isinstance(target, dict):
                raise ValueError(f"animations[{i}] 缺少 target")
            node = target.get("node")
            if node is None and "extensions" in target:
                continue
            if type(node) is not int or not 0 <= node < len(nodes):
                raise ValueError(f"{name} 片段節點索引無效")
            if target.get("path") in ("rotation", "translation", "scale"):
                transforms[node].add(name)
                if node in resolved:
                    covered.add(name)
            elif target.get("path") == "weights":
                weights[node].add(name)
    return clips, covered, transforms, weights


def _secondary(nodes, meshes, joints, resolved, transforms, weights, patterns):
    # Count matching structure separately from targeted channels. A channel can be constant.
    evidence = {}
    for group, pattern in patterns.items():
        bones = []
        morphs = set()
        animated = set()
        for i in sorted(joints - resolved.keys()):
            name = nodes[i].get("name")
            if isinstance(name, str) and pattern.search(name):
                bones.append(name)
                animated.update(transforms.get(i, ()))
        for i, node in enumerate(nodes):
            index = node.get("mesh")
            if type(index) is not int or not 0 <= index < len(meshes):
                continue
            mesh = meshes[index]
            extras = mesh.get("extras", {})
            names = extras.get("targetNames", []) if isinstance(extras, dict) else []
            if not isinstance(names, list):
                continue
            count = max((len(p["targets"]) for p in _objects(mesh, "primitives")
                         if isinstance(p.get("targets"), list)), default=0)
            for name in names[:count]:
                if isinstance(name, str) and pattern.search(name):
                    morphs.add(name)
                    animated.update(weights.get(i, ()))
        evidence[group] = {"bones": sorted(bones), "morphs": sorted(morphs),
                           "clips": sorted(animated)}
    return evidence


def audit_rig(doc: dict, profile: dict) -> dict:
    """Aliases replace candidates per bone. Secondary patterns merge by group.

    required_clips needs a named channel on a core joint. required_secondary
    needs a matching non-core skin joint or named morph target. Neither implies
    valid sampler contents, physical simulation, or an artistic pass.
    """
    errors, warnings = [], [LIMIT]
    facts = {"joints": 0, "bones": {}, "clips": [], "covered_clips": [],
             "secondary": {}, "dynamics_verified": False}
    try:
        if not isinstance(doc, dict):
            raise ValueError("GLB JSON 必須是物件")
        choices, patterns, required, clips = _settings(profile)
        nodes = _objects(doc, "nodes")
        joints = set()
        for i, skin in enumerate(_objects(doc, "skins")):
            ids = skin.get("joints")
            if not isinstance(ids, list) or not ids or any(
                    type(j) is not int or not 0 <= j < len(nodes) for j in ids):
                raise ValueError(f"skins[{i}].joints 索引無效")
            if len(set(ids)) != len(ids):
                raise ValueError(f"skins[{i}].joints 重複")
            joints.update(ids)
        if not joints:
            raise ValueError("缺少 skins 蒙皮骨架")
        facts["joints"] = len(joints)
        resolved = _resolve(nodes, joints, choices, errors)
        facts["bones"] = {key: nodes[i]["name"] for i, key in resolved.items()}
        names, covered, transforms, weights = _tracks(doc, nodes, resolved, errors)
        facts["clips"], facts["covered_clips"] = sorted(names), sorted(covered)
        for name in clips:
            if name not in names:
                errors.append(f"缺少片段 {name}")
            elif name not in covered:
                errors.append(f"{name} 無核心骨變換通道")
        secondary = _secondary(nodes, _objects(doc, "meshes"), joints, resolved, transforms, weights, patterns)
        facts["secondary"] = secondary
        for group, info in secondary.items():
            if not info["bones"] and not info["morphs"]:
                (errors if group in required else warnings).append(f"{group} 未見次級骨或形態鍵")
            elif not info["clips"]:
                warnings.append(f"{group} 有次級結構，未見具名片段驅動通道")
            elif missing := covered.difference(info["clips"]):
                count = len(covered) - len(missing)
                warnings.append(f"{group} 次級通道覆蓋 {count}/{len(covered)} 個核心片段，缺少通道不代表缺陷")
    except (ValueError, re.error, OverflowError) as exc:
        errors.append(str(exc))
    return {"errors": errors, "warnings": warnings, "facts": facts}
