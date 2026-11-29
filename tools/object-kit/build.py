"""Builds the everyday-object part kits and delivers them to the game repo (cosmos_chimera ADR-0016).

blender -b --factory-startup --python tools/object-kit/build.py -- [--functions Hoe,Barrel] [--eras Primal,Future]
        [--regions Ocean,Gale|none] [--skip-shared] [--no-export] [--render <dir>]

Per function writes Assets/_Project/Art/Objects/<Family>/<Function>/<Function>.fbx holding, for every era, every slot
variant as an object named <Era>_<slot>_v<k> (k < 6), ordered by the slot's look axis (kit_lib.SLOT_AXIS, Q-A44), plus
one broken shape <Era>_<slot>_dmg per slot (Q-A43), all in the function frame, and updates
Assets/_Project/Art/Objects/object-kit.json (slots, triangle counts, budget, per-file geometry hashes). A file whose
geometry hash is unchanged is not rewritten, so a rebuild only touches what changed (no LFS upload, no reimport).
Fails loudly when any assembled combination can exceed the budget. --render writes one lineup sheet per function:
8 era columns x 3 combos. Four-planet forms (kit_forms.regional) go to <Function>_<Region>.fbx and
functions.<F>.regions.<Region>.<Era>. Exporting needs every era: a file holds them all.
"""
import argparse
import hashlib
import json
import math
import os
import sys

from array import array

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_forms  # noqa: E402
import glob  # noqa: E402
import importlib  # noqa: E402

# Each forms_<group>.py registers its functions into kit_forms.FUNCTIONS on import; sorted so the order is fixed.
for _path in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "forms_*.py"))):
    importlib.import_module(os.path.splitext(os.path.basename(_path))[0])
from kit_lib import ERAS, REGIONS, SLOT_AXIS, VARIANTS, Part, break_part, finish, morph, rng_for, slot_score  # noqa: E402

# 2: variants ordered by SLOT_AXIS (Q-A44) and one <slot>_dmg per slot (Q-A43); every delivered kit changes.
# 3: one file per (function, set) with <Era>_ object prefixes, plus manifest "hashes"; geometry unchanged.
GENERATOR_VERSION = 3
BUDGET = {"carried": 600, "scene": 1500, "machine": 4000}
_FORGE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAME = os.environ.get("COSMIMERA_GAME") or os.path.join(os.path.dirname(_FORGE), "cosmos_chimera")
OUT = os.path.join(GAME, "Assets", "_Project", "Art", "Objects")


def build_one(name, era, region=None):
    """Builds all slot variants of one (function, era[, region]) into a fresh collection; returns (collection, tris table).
    The shared form keeps its original rng keys, so adding regions never changes a delivered shared kit."""
    spec = kit_forms.FUNCTIONS[name]
    form = kit_forms.REGIONAL[name][region] if region else spec["form"]
    key = (name, era, region) if region else (name, era)
    coll = bpy.data.collections.new("%s_%s_%s" % (name, era, region or "shared"))
    bpy.context.scene.collection.children.link(coll)
    tris = {}
    tris_dmg = {}
    distinct = {}
    for si, slot in enumerate(spec["slots"]):
        for cut in (False, True):
            obs, tris[slot] = [], []
            seen = set()
            for k in range(VARIANTS):
                part = Part(era, rng_for(*key, slot, k), rng_for(*key, "frame"), region)
                form(part, slot)
                morph(part, k, cut)
                if not part.bm.faces:
                    raise SystemExit("empty slot %s/%s/%s v%d" % (name, era, slot, k))
                ob, t = finish(part, "%s_v%d" % (slot, k), coll)
                obs.append(ob)
                tris[slot].append(t)
                seen.add(tuple(round(c, 4) for v in ob.data.vertices for c in v.co))
            distinct[slot] = len(seen)
            if len(seen) > 1 or cut:
                break
            for ob in obs:
                mesh = ob.data
                bpy.data.objects.remove(ob)
                bpy.data.meshes.remove(mesh)
        # Q-A44: v0 ... v5 run from least to most of the slot's axis; the raw build index breaks ties so the order is
        # stable. Two passes: Blender suffixes a name that is still taken (".001") instead of swapping.
        axis = SLOT_AXIS[spec["family"]][si]
        order = sorted(range(VARIANTS), key=lambda k: (round(slot_score(obs[k], axis), 6), k))
        for k, ob in enumerate(obs):
            ob.name = ob.data.name = "%s_tmp%d" % (slot, k)
        for rank, k in enumerate(order):
            obs[k].name = obs[k].data.name = "%s_v%d" % (slot, rank)
        tris[slot] = [tris[slot][k] for k in order]
        # Q-A43: one broken shape per slot, from the middle-ranked variant so it sits near the usual look.
        k = order[VARIANTS // 2]
        part = Part(era, rng_for(*key, slot, k), rng_for(*key, "frame"), region)
        form(part, slot)
        morph(part, k, cut)
        break_part(part, rng_for(*key, slot, "dmg"))
        if not part.bm.faces:
            raise SystemExit("empty broken slot %s/%s/%s" % (name, era, slot))
        _, tris_dmg[slot] = finish(part, "%s_dmg" % slot, coll)
    return coll, tris, tris_dmg, distinct


def triangulate(coll):
    """Unity's FBX importer discards non-planar n-gons as self-intersecting (holes in the part); Blender
    splits them cleanly. Triangle count is unchanged: the budget already counts triangles."""
    for o in coll.objects:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(o.data)
        bm.free()


def digest(objects):
    """Hash of everything the export writes: names, transforms, materials, triangles with their corner normals and
    COLOR_0. Canonical: each polygon starts at its smallest corner and polygons are sorted, because the bevel input
    comes from Python sets of BMEdges (address order), so face and loop order differ between runs of an identical
    shape. A different triangulation or any moved vertex still changes the hash."""
    h = hashlib.sha256()
    for o in sorted(objects, key=lambda x: x.name):
        me = o.data
        h.update(("%s|%s|%s" % (o.name, me.name, ",".join(m.name for m in me.materials))).encode())
        h.update(array("f", [c for row in o.matrix_world for c in row]).tobytes())
        co = array("f", [0]) * (len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        vi = array("i", [0]) * len(me.loops)
        me.loops.foreach_get("vertex_index", vi)
        nrm = array("f", [0]) * (len(me.loops) * 3)
        me.corner_normals.foreach_get("vector", nrm)
        cols = []
        for ca in me.color_attributes:
            if ca.domain != "POINT":
                raise SystemExit("digest expects POINT colours, got %s on %s" % (ca.domain, o.name))
            c = array("f", [0]) * (len(ca.data) * 4)
            ca.data.foreach_get("color", c)
            cols.append(c)
        polys = []
        for poly in me.polygons:
            corners = []
            for li in range(poly.loop_start, poly.loop_start + poly.loop_total):
                v = vi[li]
                # Rounded like kit_lib._key: an ulp of drift is not a different kit.
                corners.append(tuple(round(x, 5) for x in co[3 * v:3 * v + 3])
                               + tuple(round(x, 4) for x in nrm[3 * li:3 * li + 3])
                               + tuple(round(x, 4) for c in cols for x in c[4 * v:4 * v + 4]))
            k = corners.index(min(corners))
            polys.append((poly.material_index,) + tuple(corners[k:] + corners[:k]))
        polys.sort()
        h.update(repr(polys).encode())
    return h.hexdigest()


def export_set(colls, path, rel, hashes, old_hashes):
    """Writes one (function, set) file holding every era's collection; skips it when the geometry hash is unchanged.
    Objects are renamed from the build tag "<tag>:<leaf>" to "<Era>_<leaf>", the name the game parses."""
    parent = bpy.data.collections.new("export")
    bpy.context.scene.collection.children.link(parent)
    objects = []
    for era, coll in colls.items():
        parent.children.link(coll)
        for o in coll.objects:
            want = "%s_%s" % (era, o.name.split(":", 1)[1])
            o.name = o.data.name = want
            if o.name != want or o.data.name != want:
                raise SystemExit("name %s taken in %s" % (want, rel))
            objects.append(o)
    hashes[rel] = digest(objects)
    if old_hashes.get(rel) == hashes[rel] and os.path.exists(path):
        print("SKIP %s" % rel)
    else:
        export(parent, path)
    bpy.context.scene.collection.children.unlink(parent)
    bpy.data.collections.remove(parent)


def export(coll, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, collection=coll.name, object_types={"MESH"}, mesh_smooth_type="FACE",
                             use_mesh_modifiers=False, bake_anim=False, add_leaf_bones=False, path_mode="RELATIVE",
                             embed_textures=False, colors_type="LINEAR", apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y")


def render_sheet(name, colls, out_dir, region=None):
    """8 era columns x 3 variant combos, 3/4 ortho view, preview toon materials."""
    sc = bpy.context.scene
    sheet = bpy.data.collections.new("sheet_" + name)
    sc.collection.children.link(sheet)
    spec = kit_forms.FUNCTIONS[name]
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for coll in colls.values():
        for o in coll.objects:
            for c in o.bound_box:
                lo = Vector(map(min, lo, Vector(c)))
                hi = Vector(map(max, hi, Vector(c)))
    size = hi - lo
    cell = max(size.x, size.y, size.z * 0.6) * 1.5
    rowh = size.z * 1.25 + cell * 0.2
    for ci, era in enumerate(ERAS):
        coll = colls[era]
        for row in range(3):
            pick = rng_for("sheet", name, row)
            for slot in spec["slots"]:
                k = pick.randrange(VARIANTS)
                # The bottom row shows the broken shapes (Q-A43).
                leaf = "%s_dmg" % slot if row == 2 else "%s_v%d" % (slot, k)
                src = coll.objects["%s:%s" % (era if region is None else "%s@%s" % (era, region), leaf)]
                o = bpy.data.objects.new("%s_%s_%d_%s" % (name, era, row, slot), src.data)
                o.matrix_world = Matrix.Translation((ci * cell, 0, -row * rowh))
                sheet.objects.link(o)
        txt = bpy.data.curves.new("lbl_" + era, "FONT")
        txt.body = era
        txt.size = cell * 0.13
        txt.align_x = "CENTER"
        t = bpy.data.objects.new("lbl_" + era, txt)
        t.location = (ci * cell, 0, hi.z + cell * 0.12)
        t.rotation_euler = (math.radians(90), 0, math.radians(25))
        sheet.objects.link(t)
    for coll in colls.values():
        coll.hide_render = True
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 2400
    sc.render.resolution_y = 1100
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("kit")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.36, 0.4, 1)
    sc.world = w
    if "kit_sun" not in bpy.data.objects:
        sun = bpy.data.objects.new("kit_sun", bpy.data.lights.new("kit_sun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
        sc.collection.objects.link(sun)
    cam = bpy.data.objects.get("kit_cam") or bpy.data.objects.new("kit_cam", bpy.data.cameras.new("kit_cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    width = 8 * cell
    height = 3 * rowh + cell * 0.3
    cam.data.ortho_scale = max(width * 1.05, height * 1.05 * 2400 / 1100)
    centre = Vector((3.5 * cell, 0, (hi.z + cell * 0.2 - 2 * rowh + lo.z) / 2))
    yaw, pitch = math.radians(-25), math.radians(14)
    d = Vector((math.sin(-yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam.location = centre + d * 50
    cam.rotation_euler = (math.radians(90) - pitch, 0, -yaw)
    sc.camera = cam
    os.makedirs(out_dir, exist_ok=True)
    sc.render.filepath = os.path.join(out_dir, "objects-%s%s.png" % (name, "-" + region if region else ""))
    bpy.ops.render.render(write_still=True)
    bpy.data.collections.remove(sheet)
    for coll in colls.values():
        coll.hide_render = False
    return sc.render.filepath


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", default=",".join(kit_forms.FUNCTIONS))
    ap.add_argument("--eras", default=",".join(ERAS))
    ap.add_argument("--regions", default=",".join(REGIONS), help="'none' builds only the shared forms")
    ap.add_argument("--skip-shared", action="store_true")
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--render")
    a = ap.parse_args(argv)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    manifest_path = os.path.join(OUT, "object-kit.json")
    manifest = {"generator_version": GENERATOR_VERSION, "variants": VARIANTS, "budget": BUDGET, "functions": {},
                "hashes": {}}
    old_hashes = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            old = json.load(f)
        if old.get("generator_version") == GENERATOR_VERSION:
            manifest["functions"] = old.get("functions", {})
            manifest["hashes"] = dict(old.get("hashes", {}))
            old_hashes = old.get("hashes", {})
    if not a.no_export and sorted(a.eras.split(",")) != sorted(ERAS):
        raise SystemExit("one kit file holds every era: drop --eras or add --no-export")
    over = []
    regions = [] if a.regions == "none" else a.regions.split(",")
    for name in a.functions.split(","):
        spec = kit_forms.FUNCTIONS[name]
        entry = manifest["functions"].setdefault(name, {"family": spec["family"], "size": spec["size"],
                                                         "slots": list(spec["slots"]), "eras": {}})
        targets = [] if a.skip_shared else [None]
        targets += [r for r in regions if r in kit_forms.REGIONAL.get(name, {})]
        for region in targets:
            eras = entry["eras"] if region is None else entry.setdefault("regions", {}).setdefault(region, {})
            colls = {}
            for era in a.eras.split(","):
                coll, tris, tris_dmg, distinct = build_one(name, era, region)
                same = [k for k, n in distinct.items() if n < 2]
                if same:
                    print("SAME %s %s %s %s" % (name, era, region or "", same))
                colls[era] = coll
                # Q-A43: the broken shape stays inside the same budget, so it joins each slot's worst case.
                worst = sum(max(max(v), tris_dmg[s]) for s, v in tris.items())
                rel = "%s/%s/%s%s.fbx" % (spec["family"], name, name, "_" + region if region else "")
                eras[era] = {"file": rel, "tris": tris, "tris_dmg": tris_dmg, "max_assembled": worst, "distinct": distinct}
                if worst > BUDGET[spec["size"]]:
                    over.append("%s/%s/%s: %d > %d %s" % (name, era, region or "shared", worst, BUDGET[spec["size"]],
                                                          {k: max(v) for k, v in tris.items()}))
                triangulate(coll)
                # Object names are global in a .blend: free "<slot>_v<k>" for the next era's build.
                tag = era if region is None else "%s@%s" % (era, region)
                for o in coll.objects:
                    o.data.name = "%s:%s" % (tag, o.data.name)
                    o.name = "%s:%s" % (tag, o.name)
                print("KIT %s %s %s max_assembled=%d" % (name, era, region or "shared", worst))
            if a.render and len(colls) == len(ERAS):
                print("SHEET", render_sheet(name, colls, a.render, region))
            if not a.no_export:
                export_set(colls, os.path.join(OUT, rel), rel, manifest["hashes"], old_hashes)
            # Meshes too: an orphan keeping "<Era>_<leaf>" would push the next set's export names to ".001".
            for coll in colls.values():
                for o in list(coll.objects):
                    mesh = o.data
                    bpy.data.objects.remove(o)
                    bpy.data.meshes.remove(mesh)
                bpy.data.collections.remove(coll)
    if not a.no_export:
        os.makedirs(OUT, exist_ok=True)
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
    if over:
        raise SystemExit("triangle budget exceeded:\n  " + "\n  ".join(over))


if __name__ == "__main__":
    main()
