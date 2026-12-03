"""Build editable garment simulation modifiers in Blender 5.2+."""
import argparse
from pathlib import Path
import sys

import bpy

MODIFIER = "ACG Garment Dynamics"
ASSET = "Cloth Dynamics (Experimental)"
FIT_SOLVERS = {
    "tight": "mass-spring", "fitted": "mass-spring",
    "regular": "xpbd", "loose": "xpbd",
}


def dynamics_asset(name):
    asset_file = (Path(bpy.utils.system_resource("DATAFILES")) / "assets" / "nodes"
                  / "geometry_nodes_dynamics_assets.blend")
    for graph in bpy.data.node_groups:
        if graph.get("acg_garment_asset") == name:
            return graph
    with bpy.data.libraries.load(str(asset_file), link=False) as (source, target):
        if name not in source.node_groups:
            raise RuntimeError(f"{name} missing from {asset_file}")
        target.node_groups = [name]
    graph = target.node_groups[0]
    graph["acg_garment_asset"] = name
    return graph


def anchor_group(obj, group_name):
    if group_name:
        group = obj.vertex_groups[group_name]
        weights = [next((g.weight for g in v.groups if g.group == group.index), 0.0)
                   for v in obj.data.vertices]
        if max(weights) <= 0 or min(weights) >= 1:
            raise ValueError(f"{obj.name}: pin group needs attached and movable vertices")
        return group

    # Starter seam for upright garments. Supply a painted group for other orientations.
    heights = [(obj.matrix_world @ v.co).z for v in obj.data.vertices]
    span = max(heights) - min(heights)
    if span < 1e-7:
        raise ValueError(f"{obj.name}: flat garment requires an explicit pin group")
    cutoff = max(heights) - span * 0.12
    indices = [i for i, z in enumerate(heights) if z >= cutoff]
    name = "ACG Garment Upper Seam"
    group = obj.vertex_groups.get(name)
    if group and any(g.group == group.index and g.weight > 0
                     for v in obj.data.vertices for g in v.groups):
        return anchor_group(obj, name)
    group = group or obj.vertex_groups.new(name=name)
    group.add(indices, 1.0, "REPLACE")
    return group


def painted_pins(obj, name):
    group = obj.vertex_groups.get(name)
    weights = {}
    if group:
        for vertex in obj.data.vertices:
            for entry in vertex.groups:
                if entry.group == group.index and entry.weight > 0:
                    weights.setdefault(entry.weight, []).append(vertex.index)
    return weights


def wardrobe_anchor_group(obj, group_name):
    active = obj.data
    meshes = [active]
    for key in ("wardrobeOriginal", "wardrobeAlternate"):
        if key in obj and bpy.data.meshes[obj[key]] not in meshes:
            meshes.append(bpy.data.meshes[obj[key]])
    if len(meshes) == 1:
        return anchor_group(obj, group_name)
    try:
        if group_name:
            for mesh in meshes:
                obj.data = mesh
                if painted_pins(obj, group_name):
                    break
            else:
                raise ValueError(f"{obj.name}: missing painted pins {group_name!r}")
        source = obj.data
        name = anchor_group(obj, group_name).name
        weights = painted_pins(obj, name)
        for mesh in meshes:
            if mesh == source:
                continue
            obj.data = mesh
            if painted_pins(obj, name):
                anchor_group(obj, name)
                continue
            # Painted indices refer to specific seams and require matching connectivity.
            if (len(mesh.vertices) != len(source.vertices)
                    or len(mesh.polygons) != len(source.polygons)
                    or any(a.vertices[:] != b.vertices[:]
                           for a, b in zip(mesh.polygons, source.polygons))):
                if group_name:
                    raise ValueError(f"{mesh.name}: paint {name!r} on the alternate topology")
                anchor_group(obj, None)
                continue
            target = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            for weight, indices in weights.items():
                target.add(indices, weight, "REPLACE")
            anchor_group(obj, name)
    finally:
        obj.data = active
    return obj.vertex_groups[name]


def apply_collision(obj, mod, body):
    """Use the evaluated body mesh as the only contact surface for this garment."""
    if body == obj or body.type != "MESH" or not body.data.polygons:
        raise ValueError("collider must be a separate mesh with faces")
    collection = next((c for c in body.users_collection
                       if c.get("acg_collision_body") == body and len(c.all_objects) == 1), None)
    if collection is None:
        collection = bpy.data.collections.new(f"ACG Collision - {body.name}")
        collection.objects.link(body)
        collection["acg_collision_body"] = body
    if mod.type == "CLOTH":
        if not any(m.type == "COLLISION" for m in body.modifiers):
            body.modifiers.new("ACG Body Collision", "COLLISION")
        settings = mod.collision_settings
        settings.collection = collection
        settings.use_collision = True
        settings.collision_quality = 5
        settings.distance_min = 0.002
    else:
        asset = dynamics_asset("Collider")
        collider = next((m for m in body.modifiers if m.type == "NODES"
                         and m.node_group and m.node_group.get("acg_body_collider")), None)
        if collider is None:
            collider = body.modifiers.new("ACG Deforming Body Collider", "NODES")
            graph = bpy.data.node_groups.new("ACG Deforming Collider", "GeometryNodeTree")
            for direction in ("INPUT", "OUTPUT"):
                graph.interface.new_socket(name="Geometry", in_out=direction,
                                           socket_type="NodeSocketGeometry")
            source = graph.nodes.new("NodeGroupInput")
            sink = graph.nodes.new("NodeGroupOutput")
            contact = graph.nodes.new("GeometryNodeGroup")
            contact.node_tree = asset
            contact.inputs["Deforming"].default_value = True
            contact.inputs["Edge Contacts"].default_value = True
            graph.links.new(source.outputs["Geometry"], contact.inputs["Geometry"])
            graph.links.new(contact.outputs["Geometry"], sink.inputs["Geometry"])
            graph["acg_body_collider"] = True
            collider.node_group = graph
        dynamics = next(n for n in mod.node_group.nodes if n.bl_idname == "GeometryNodeGroup"
                        and n.node_tree.get("acg_garment_asset") == ASSET)
        dynamics.inputs["Effectors Collection"].default_value = collection
        dynamics.inputs["Collision Radius"].default_value = 0.002


def configure(obj, fit, pins=None, body=None):
    solver = FIT_SOLVERS[fit]
    if obj.type != "MESH" or not obj.data.polygons:
        raise ValueError(f"{obj.name}: garment needs a mesh with faces")
    old = obj.modifiers.get(MODIFIER)
    if old and not obj.get("acg_garment_solver"):
        raise ValueError(f"{obj.name}: modifier name already in use")
    if any(m != old and m.type == "CLOTH" for m in obj.modifiers):
        raise ValueError(f"{obj.name}: resolve existing cloth modifier first")
    graph = dynamics_asset(ASSET) if solver == "xpbd" else None
    anchors = wardrobe_anchor_group(obj, pins)
    mod = obj.modifiers.new(MODIFIER, "NODES" if graph else "CLOTH")
    try:
        if graph:
            wrapper = bpy.data.node_groups.new(f"{obj.name} cloth setup", "GeometryNodeTree")
            for direction in ("INPUT", "OUTPUT"):
                wrapper.interface.new_socket(name="Geometry", in_out=direction,
                                             socket_type="NodeSocketGeometry")
            source = wrapper.nodes.new("NodeGroupInput")
            sink = wrapper.nodes.new("NodeGroupOutput")
            dynamics = wrapper.nodes.new("GeometryNodeGroup")
            dynamics.node_tree = graph
            anchor_field = wrapper.nodes.new("GeometryNodeInputNamedAttribute")
            anchor_field.data_type = "FLOAT"
            anchor_field.inputs["Name"].default_value = anchors.name
            source.location = (-400, 100)
            anchor_field.location = (-400, -100)
            sink.location = (260, 100)
            wrapper.links.new(source.outputs["Geometry"], dynamics.inputs["Geometry"])
            wrapper.links.new(anchor_field.outputs["Attribute"], dynamics.inputs["Pin Group"])
            wrapper.links.new(dynamics.outputs["Geometry"], sink.inputs["Geometry"])
            mod.node_group = wrapper
        else:
            settings = mod.settings
            settings.vertex_group_mass = anchors.name
            settings.quality = 8
            settings.tension_stiffness = 35
            settings.compression_stiffness = 35
            settings.shear_stiffness = 20
            settings.use_dynamic_mesh = True
        if body is not None:
            apply_collision(obj, mod, body)
        # Evaluate the skinned surface before adding thickness and subdivision.
        stack = list(obj.modifiers)
        position = max((i + 1 for i, m in enumerate(stack) if m.type == "ARMATURE"), default=0)
        obj.modifiers.move(stack.index(mod), position)
    except Exception:
        obj.modifiers.remove(mod)
        raise
    if old:
        previous_graph = old.node_group if old.type == "NODES" else None
        obj.modifiers.remove(old)
        if previous_graph and previous_graph.users == 0:
            bpy.data.node_groups.remove(previous_graph)
    mod.name = MODIFIER
    obj["acg_garment_solver"] = solver
    obj["acg_garment_fit"] = fit
    return mod


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--garment", nargs=2, action="append", required=True,
                        metavar=("OBJECT", "FIT"))
    parser.add_argument("--pins", nargs=2, action="append", default=[],
                        metavar=("OBJECT", "VERTEX_GROUP"))
    parser.add_argument("--body", default="Body surface", help="animated collision mesh")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    if output.exists() or output.suffix.lower() != ".blend":
        parser.error("output must be a new .blend file")
    pins = dict(args.pins)
    garments = dict(args.garment)
    if len(garments) != len(args.garment) or pins.keys() - garments.keys():
        parser.error("duplicate garment or pins for an unspecified garment")
    for name, fit in garments.items():
        if fit not in FIT_SOLVERS:
            parser.error(f"unsupported fit {fit!r}, choose from {list(FIT_SOLVERS)}")
        configure(bpy.context.scene.objects[name], fit, pins.get(name), bpy.context.scene.objects[args.body])
    bpy.context.scene.frame_set(bpy.context.scene.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))


if __name__ == "__main__":
    main()
