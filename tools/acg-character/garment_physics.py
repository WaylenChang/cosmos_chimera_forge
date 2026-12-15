"""Build editable garment simulation modifiers in Blender 5.2+."""
import argparse
import math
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


def material_surface(source, material):
    """Expose the evaluated faces of one fabric as a collision-only mesh."""
    if source.type != "MESH" or material is None or material.name not in source.data.materials:
        raise ValueError(f"{source.name}: contact material must belong to the inner mesh")
    for proxy in bpy.data.objects:
        if proxy.get("acg_contact_source") == source and proxy.get("acg_contact_material") == material:
            return proxy
    label = f"Contact surface - {source.name} - {material.name}"
    proxy = bpy.data.objects.new(label, bpy.data.meshes.new(label))
    proxy["acg_contact_source"] = source
    proxy["acg_contact_material"] = material
    graph = bpy.data.node_groups.new(label, "GeometryNodeTree")
    graph.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    geometry = graph.nodes.new("GeometryNodeObjectInfo")
    geometry.transform_space = "RELATIVE"
    geometry.inputs["Object"].default_value = source
    selector = graph.nodes.new("GeometryNodeMaterialSelection")
    selector.inputs["Material"].default_value = material
    split = graph.nodes.new("GeometryNodeSeparateGeometry")
    split.domain = "FACE"
    graph.links.new(geometry.outputs["Geometry"], split.inputs["Geometry"])
    graph.links.new(selector.outputs["Selection"], split.inputs["Selection"])
    sink = graph.nodes.new("NodeGroupOutput")
    graph.links.new(split.outputs["Selection"], sink.inputs["Geometry"])
    proxy.modifiers.new("Evaluated contact faces", "NODES").node_group = graph
    # Only the solver's collection references the proxy. It adds no rendered costume piece.
    return proxy


def contact_dependencies(obj):
    source = obj.get("acg_contact_source")
    if source:
        yield source
    for mod in obj.modifiers:
        if mod.type == 'NODES' and mod.node_group and mod.show_viewport:
            for key in ('acg_support', 'acg_follow_owner'):
                target = mod.node_group.get(key)
                if target is not None:
                    yield target
        collection = None
        if mod.name == MODIFIER and mod.type == "CLOTH":
            collection = mod.collision_settings.collection
        elif mod.name == MODIFIER and mod.type == "NODES" and mod.node_group:
            for node in mod.node_group.nodes:
                if node.type == "GROUP" and node.inputs.get("Effectors Collection"):
                    collection = node.inputs["Effectors Collection"].default_value
        if collection:
            yield from collection.all_objects


def validate_contacts(outer, surfaces):
    if len(set(surfaces)) != len(surfaces):
        raise ValueError(f"{outer.name}: duplicate contact surface")
    seen = set()
    pending = list(surfaces)
    while pending:
        obj = pending.pop()
        if obj == outer:
            raise ValueError(f"{outer.name}: cyclic garment contact")
        if obj.type != "MESH" or (not obj.data.polygons and not obj.get("acg_contact_source")):
            raise ValueError(f"{obj.name}: contact surface needs faces")
        if obj not in seen:
            seen.add(obj)
            pending.extend(contact_dependencies(obj))
            wardrobe = obj.get("acg_wardrobe_contacts")
            if wardrobe:
                pending.extend(wardrobe["acg_wardrobe_layers"].values())


def apply_collision(obj, mod, body, inner_layers=(), *, initialize=True, wardrobe=False):
    """Connect this external solver to the body and the explicitly worn inner layers."""
    surfaces = [body, *inner_layers]
    validate_contacts(obj, surfaces)
    if mod.type == "CLOTH" and mod.point_cache.is_baked:
        raise ValueError(f"{obj.name}: clear the baked cloth cache before changing contact surfaces")
    wanted = set(surfaces)
    if wardrobe:
        collection = obj.get("acg_wardrobe_contacts")
    else:
        collection = next((c for c in body.users_collection
                       if c.get("acg_collision_body") == body and not c.get("acg_wardrobe_owner")
                       and set(c.all_objects) == wanted), None)
        if "acg_wardrobe_contacts" in obj:
            del obj["acg_wardrobe_contacts"]
    if collection is None:
        collection = bpy.data.collections.new(f"ACG Collision - {obj.name}")
        for surface in surfaces:
            collection.objects.link(surface)
        collection["acg_collision_body"] = body
    if wardrobe:
        if collection.get("acg_wardrobe_owner", obj) != obj:
            raise ValueError(f"{obj.name}: wardrobe collection belongs to another garment")
        collection["acg_wardrobe_owner"] = obj
        obj["acg_wardrobe_contacts"] = collection
        collection["acg_collision_body"] = body
        collection["acg_wardrobe_layers"] = {str(i): layer for i, layer in enumerate(inner_layers)}
        refresh_wardrobe_contacts(obj)
    for surface in surfaces:
        prepare_collider(surface, mod.type)
    if mod.type == "CLOTH":
        settings = mod.collision_settings
        # Cloth holds a weak ID reference. Keep this exact set alive across BLEND reloads.
        obj["acg_cloth_contacts"] = collection
        settings.collection = collection
        settings.use_collision = True
        if initialize:
            settings.collision_quality = 5
            settings.distance_min = 0.002
    else:
        dynamics = next(n for n in mod.node_group.nodes if n.bl_idname == "GeometryNodeGroup"
                        and n.node_tree.get("acg_garment_asset") == ASSET)
        dynamics.inputs["Effectors Collection"].default_value = collection
        if initialize:
            dynamics.inputs["Collision Radius"].default_value = 0.002


def refresh_wardrobe_contacts(obj):
    """Refresh a garment's private solver collection after a wardrobe change."""
    collection = obj.get("acg_wardrobe_contacts")
    if collection is None:
        return
    active = {collection["acg_collision_body"]}
    for surface in collection["acg_wardrobe_layers"].values():
        source = surface.get("acg_contact_source", surface)
        if source.get("wardrobeStyle", "original") != "off":
            active.add(surface)
    current = set(collection.objects)
    for surface in current - active:
        collection.objects.unlink(surface)
    for surface in active - current:
        collection.objects.link(surface)


def prepare_collider(body, modifier_type):
    if modifier_type == "CLOTH":
        if not any(m.type == "COLLISION" for m in body.modifiers):
            body.modifiers.new("ACG Body Collision", "COLLISION")
            body.collision.thickness_outer = 0.001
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


def fitted_band_contact(outer, inner, reach, clearance, hem_weight, lower_band, upper_band, edge_span=0., contact_band=None, material_index=None):
    """Enforce a fitted hem's clearance after elasticity limits, using the posed waistband axis."""
    from rigid_accessory_contact import ContactGraph
    if (outer == inner or not 0 <= clearance < reach or edge_span < 0
            or not all(math.isfinite(v) for v in (reach, clearance, edge_span))):
        raise ValueError("expected distinct adjacent layers and a probe longer than the clearance")
    for obj, name in ((outer, hem_weight), (inner, lower_band), (inner, upper_band)):
        if name not in obj.vertex_groups:
            raise ValueError(f"{obj.name}: missing contact group {name}")
    graph = ContactGraph(outer, "ACG Fitted Hem Contact")
    support = graph.info(inner)
    position = graph.node("GeometryNodeInputPosition").outputs[0]

    def weight(name):
        attr = graph.node("GeometryNodeInputNamedAttribute")
        attr.data_type = "FLOAT"
        attr.inputs["Name"].default_value = name
        return attr.outputs["Attribute"]

    surface = support
    if contact_band:
        if contact_band not in inner.vertex_groups:
            raise ValueError(f"{inner.name}: missing contact patch {contact_band}")
        patch = graph.node("GeometryNodeSeparateGeometry")
        patch.domain = "FACE"
        graph.assign(patch.inputs["Geometry"], support)
        graph.assign(patch.inputs["Selection"], weight(contact_band))
        surface = patch.outputs["Selection"]

    if material_index is not None:
        material = graph.node("GeometryNodeInputMaterialIndex")
        matches = graph.node("ShaderNodeMath")
        matches.operation = "COMPARE"
        graph.assign(matches.inputs[0], material.outputs[0])
        matches.inputs[1].default_value = material_index
        matches.inputs[2].default_value = .1
        exterior = graph.node("GeometryNodeSeparateGeometry")
        exterior.domain = "FACE"
        graph.assign(exterior.inputs["Geometry"], surface)
        graph.assign(exterior.inputs["Selection"], matches.outputs[0])
        surface = exterior.outputs["Selection"]

    def band_center(name):
        stats = graph.node("GeometryNodeAttributeStatistic")
        stats.data_type = "FLOAT_VECTOR"
        graph.assign(stats.inputs["Geometry"], support)
        graph.assign(stats.inputs["Selection"], weight(name))
        graph.assign(stats.inputs["Attribute"], position)
        return stats.outputs["Mean"]

    bottom = band_center(lower_band)
    axis = graph.vector("NORMALIZE", graph.vector("SUBTRACT", band_center(upper_band), bottom))
    relative = graph.vector("SUBTRACT", position, bottom)
    along = graph.vector("SCALE", axis, graph.vector("DOT_PRODUCT", relative, axis))
    radial = graph.vector("NORMALIZE", graph.vector("SUBTRACT", relative, along))
    def radial_depth(origin):
        probe = graph.node("GeometryNodeRaycast")
        graph.assign(probe.inputs["Target Geometry"], surface)
        graph.assign(probe.inputs["Source Position"], graph.vector("ADD", origin, graph.vector("SCALE", radial, reach)))
        graph.assign(probe.inputs["Ray Direction"], graph.vector("SCALE", radial, -1.0))
        probe.inputs["Ray Length"].default_value = reach + clearance
        gap = graph.node("ShaderNodeMath")
        gap.operation = "SUBTRACT"
        gap.inputs[0].default_value = reach + clearance
        graph.assign(gap.inputs[1], probe.outputs["Hit Distance"])
        valid = graph.node("ShaderNodeMath")
        valid.operation = "MULTIPLY"
        graph.assign(valid.inputs[0], gap.outputs[0])
        graph.assign(valid.inputs[1], probe.outputs["Is Hit"])
        return valid.outputs[0]

    def edge_contact(mesh, target):
        edges = graph.node("GeometryNodeInputMeshEdgeVertices")
        segment = graph.vector("SUBTRACT", edges.outputs["Position 2"], edges.outputs["Position 1"])
        length = graph.node("ShaderNodeVectorMath")
        length.operation = "LENGTH"
        graph.assign(length.inputs[0], segment)
        hit = graph.node("GeometryNodeRaycast")
        graph.assign(hit.inputs["Target Geometry"], target)
        graph.assign(hit.inputs["Source Position"], edges.outputs["Position 1"])
        graph.assign(hit.inputs["Ray Direction"], segment)
        graph.assign(hit.inputs["Ray Length"], length.outputs["Value"])
        stats = graph.node("GeometryNodeAttributeStatistic")
        stats.domain = "EDGE"
        graph.assign(stats.inputs["Geometry"], mesh)
        graph.assign(stats.inputs["Attribute"], hit.outputs["Is Hit"])
        return stats.outputs["Max"]

    # Check both edge directions: a narrow waist triangle can enter a wide hem face.
    hem = graph.node("GeometryNodeSeparateGeometry")
    hem.domain = "FACE"
    graph.assign(hem.inputs["Geometry"], graph.geo)
    graph.assign(hem.inputs["Selection"], weight(hem_weight))
    contact = graph.node("ShaderNodeMath")
    contact.operation = "MAXIMUM"
    graph.assign(contact.inputs[0], edge_contact(hem.outputs["Selection"], surface))
    graph.assign(contact.inputs[1], edge_contact(surface, hem.outputs["Selection"]))
    # Concentric shells can exchange radial order without their triangle edges meeting.
    # From an enclosed hem point both radial directions exit the supporting exterior.
    def exit_hit(direction, distance):
        ray = graph.node("GeometryNodeRaycast")
        graph.assign(ray.inputs["Target Geometry"], surface)
        graph.assign(ray.inputs["Source Position"], position)
        graph.assign(ray.inputs["Ray Direction"], direction)
        graph.assign(ray.inputs["Ray Length"], distance)
        facing = graph.node("ShaderNodeMath")
        facing.operation = "GREATER_THAN"
        graph.assign(facing.inputs[0], graph.vector("DOT_PRODUCT", ray.outputs["Hit Normal"], direction))
        facing.inputs[1].default_value = .1
        return facing.outputs[0]

    box = graph.node("GeometryNodeBoundBox")
    graph.assign(box.inputs["Geometry"], surface)
    diameter = graph.node("ShaderNodeVectorMath")
    diameter.operation = "DISTANCE"
    graph.assign(diameter.inputs[0], box.outputs["Max"])
    graph.assign(diameter.inputs[1], box.outputs["Min"])
    inside = graph.node("ShaderNodeMath")
    inside.operation = "MULTIPLY"
    graph.assign(inside.inputs[0], exit_hit(radial, reach))
    graph.assign(inside.inputs[1], exit_hit(graph.vector("SCALE", radial, -1.), diameter.outputs["Value"]))
    any_inside = graph.node("GeometryNodeAttributeStatistic")
    graph.assign(any_inside.inputs["Geometry"], hem.outputs["Selection"])
    graph.assign(any_inside.inputs["Attribute"], inside.outputs[0])
    active = graph.node("ShaderNodeMath")
    active.operation = "MAXIMUM"
    graph.assign(active.inputs[0], contact.outputs[0])
    graph.assign(active.inputs[1], any_inside.outputs["Max"])
    depth = radial_depth(position)
    if edge_span > 0:
        # A triangle can cross the waistband even when its upper vertices sit beyond the rim.
        height = graph.vector("DOT_PRODUCT", position, axis)
        def extent(geometry, output):
            node = graph.node("GeometryNodeAttributeStatistic")
            graph.assign(node.inputs["Geometry"], geometry)
            graph.assign(node.inputs["Attribute"], height)
            return node.outputs[output]
        touching = graph.node("ShaderNodeMath")
        touching.operation = "GREATER_THAN"
        graph.assign(touching.inputs[0], extent(surface, "Max"))
        graph.assign(touching.inputs[1], extent(graph.geo, "Min"))
        for step in (edge_span / 2, edge_span):
            projected = radial_depth(graph.vector("SUBTRACT", position, graph.vector("SCALE", axis, step)))
            enabled = graph.node("ShaderNodeMath")
            enabled.operation = "MULTIPLY"
            graph.assign(enabled.inputs[0], projected)
            graph.assign(enabled.inputs[1], touching.outputs[0])
            larger = graph.node("ShaderNodeMath")
            larger.operation = "MAXIMUM"
            graph.assign(larger.inputs[0], depth)
            graph.assign(larger.inputs[1], enabled.outputs[0])
            depth = larger.outputs[0]
    travel = graph.node("ShaderNodeMath")
    travel.operation = "MULTIPLY"
    graph.assign(travel.inputs[0], depth)
    graph.assign(travel.inputs[1], weight(hem_weight))
    move = graph.node("GeometryNodeSetPosition")
    graph.assign(move.inputs["Geometry"], graph.geo)
    graph.assign(move.inputs["Selection"], active.outputs[0])
    graph.assign(move.inputs["Offset"], graph.vector("SCALE", radial, travel.outputs[0]))
    graph.assign(graph.output, move.outputs[0])
    graph.tree["acg_support"] = inner
    return graph.modifier


# Starting values for single-layer simulation meshes, not measured fabric data.
# density (kg/m²), bending stiffness, stretch compliance, bend compliance,
# damping, friction, contact radius (m).
FABRICS = {
    "silk":   (0.075, 0.08, 0.04, 0.85, 0.6, 0.22, 0.0010),
    "cotton": (0.180, 0.45, 0.06, 0.52, 1.2, 0.48, 0.0018),
    "denim":  (0.380, 1.80, 0.02, 0.20, 1.8, 0.65, 0.0025),
    "knit":   (0.240, 0.25, 0.24, 0.70, 1.5, 0.60, 0.0020),
}


def apply_fabric(obj, mod, fabric):
    density, bend, stretch, flex, damping, friction, radius = FABRICS[fabric]
    mesh = obj.data
    transform = obj.matrix_world.to_3x3()
    area = 0.0
    for tri in mesh.loop_triangles:
        a, b, c = (mesh.vertices[i].co for i in tri.vertices)
        area += (transform @ (b - a)).cross(transform @ (c - a)).length * 0.5
    if not math.isfinite(area) or area <= 0:
        raise ValueError(f"{obj.name}: fabric requires nonzero world area")
    # Both backends accept mass per vertex. Keep total mass independent of tessellation.
    mass = density * area / len(mesh.vertices)
    if mod.type == "CLOTH":
        settings = mod.settings
        settings.mass = mass
        settings.quality = 12
        settings.tension_stiffness = settings.compression_stiffness = 2 / (1 + 12 * stretch)
        settings.shear_stiffness = settings.tension_stiffness * 0.5
        # Fixed drag overwhelms the small vertex masses of a fine simulation mesh.
        settings.bending_stiffness = bend * .001
        settings.air_damping = 15 * mass * damping
        settings.tension_damping = settings.compression_damping = settings.shear_damping = 80 * mass * damping
        settings.bending_damping = 2 * mass * damping
        contact = mod.collision_settings
        contact.distance_min = radius
        contact.collision_quality = 8
        contact.use_self_collision = True
        contact.self_distance_min = radius
        contact.self_friction = 10 * friction
        actual = settings.mass
    else:
        node = next(n for n in mod.node_group.nodes if n.bl_idname == "GeometryNodeGroup"
                    and n.node_tree.get("acg_garment_asset") == ASSET)
        for key, value in {"Mass": mass, "Stretchiness": stretch, "Bendiness": flex,
                           "Linear Damping": damping, "Friction": friction, "Collision Radius": radius,
                           "Substeps": 10, "Constraint Steps": 20}.items():
            node.inputs[key].default_value = value
        actual = node.inputs["Mass"].default_value
    if not math.isclose(actual, mass, rel_tol=1e-5):
        raise ValueError(f"{obj.name}: vertex mass {mass} outside solver range")


def configure(obj, fit, pins=None, body=None, inner_layers=(), *, fabric=None):
    fabric = fabric or obj.get("acg_fabric", "cotton")
    if fabric not in FABRICS:
        raise ValueError(f"Unknown fabric {fabric}")
    surfaces = ([body] if body is not None else []) + list(inner_layers)
    validate_contacts(obj, surfaces)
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
            settings.use_dynamic_mesh = True
        if surfaces:
            apply_collision(obj, mod, surfaces[0], surfaces[1:])
        elif mod.type == "CLOTH":
            mod.collision_settings.use_collision = False
        apply_fabric(obj, mod, fabric)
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
    if mod.type != "CLOTH" and "acg_cloth_contacts" in obj:
        del obj["acg_cloth_contacts"]
    mod.name = MODIFIER
    obj["acg_garment_solver"] = solver
    obj["acg_garment_fit"] = fit
    obj["acg_fabric"] = fabric
    return mod


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--garment", nargs=2, action="append", default=[],
                        metavar=("OBJECT", "FIT"))
    parser.add_argument("--fabric", nargs=2, action="append", default=[], metavar=("OBJECT", "MATERIAL"),
                        help="Per-garment preset: " + ", ".join(FABRICS))
    parser.add_argument("--pins", nargs=2, action="append", default=[],
                        metavar=("OBJECT", "VERTEX_GROUP"))
    parser.add_argument("--over", nargs=2, action="append", default=[],
                        metavar=("OUTER", "INNER"), help="add an evaluated inner garment surface")
    parser.add_argument("--over-material", nargs=3, action="append", default=[],
                        metavar=("OUTER", "INNER", "MATERIAL"), help="contact evaluated faces of one material")
    parser.add_argument("--contacts", metavar="OUTER", action="append", default=[],
                        help="update only the contact surfaces of an existing ACG solver")
    parser.add_argument("--body", default="Body surface", help="animated collision mesh")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    output = args.output.resolve()
    if output.exists() or output.suffix.lower() != ".blend":
        parser.error("output must be a new .blend file")
    pins = dict(args.pins)
    garments = dict(args.garment)
    fabrics = dict(args.fabric)
    if len(fabrics) != len(args.fabric) or fabrics.keys() - garments.keys() or set(fabrics.values()) - FABRICS.keys():
        parser.error("duplicate, unknown or unassigned fabric")
    if len(garments) != len(args.garment) or len(pins) != len(args.pins) or pins.keys() - garments.keys():
        parser.error("duplicate garment or pins for an unspecified garment")
    targets = list(garments) + args.contacts
    if not targets or len(set(targets)) != len(targets):
        parser.error("specify each target once with --garment or --contacts")
    layers = {name: [] for name in targets}
    for outer, inner in args.over:
        if outer not in layers:
            parser.error(f"unspecified outer garment: {outer}")
        layers[outer].append(bpy.context.scene.objects[inner])
    for outer, inner, material in args.over_material:
        if outer not in layers:
            parser.error(f"unspecified outer garment: {outer}")
        source = bpy.context.scene.objects[inner]
        layers[outer].append(material_surface(source, bpy.data.materials.get(material)))
    for name, fit in garments.items():
        if fit not in FIT_SOLVERS:
            parser.error(f"unsupported fit {fit!r}, choose from {list(FIT_SOLVERS)}")
        configure(bpy.context.scene.objects[name], fit, pins.get(name),
                  bpy.context.scene.objects[args.body], layers[name], fabric=fabrics.get(name))
    body = bpy.context.scene.objects[args.body]
    for name in args.contacts:
        obj = bpy.context.scene.objects[name]
        mod = obj.modifiers.get(MODIFIER)
        if not mod or not obj.get("acg_garment_solver"):
            parser.error(f"{name}: missing configured garment dynamics")
        apply_collision(obj, mod, body, layers[name], initialize=False)
    bpy.context.scene.frame_set(bpy.context.scene.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))


if __name__ == "__main__":
    main()
