"""Bake secondary motion onto connected guide bones in Blender, using a character JSON spec."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_bindings import clip_bindings

# Restoring acceleration per displacement (s^-2), velocity damping (s^-1), angular excursion.
PROFILES = {
    "fringe": (480, 17, 9), "lock": (290, 14, 14), "pony_core": (245, 13, 16),
    "pony_outer": (175, 10, 22), "flyaway": (420, 18, 6), "curl": (680, 18, 12),
    "braid": (590, 16, 12), "pendant": (140, 9, 26),
}
UP = Vector((0, 0, 1))


def limit_direction(direction, rest, angle):
    turn = rest.rotation_difference(direction)
    if turn.angle > angle:
        return Quaternion(turn.axis, angle) @ rest
    return direction


def solve(previous, current, old_rest, rest, spheres, outward, conf, dt, time, wind, neighbor):
    profile = conf["profile"]
    k, damping, cap = PROFILES[profile]
    variation = conf.get("variation", 0)
    damping *= 1 + variation
    k *= 1 - variation
    wet = conf.get("water", "dry")
    h = dt / 5
    lengths = [(b-a).length for a,b in zip(rest,rest[1:])]
    for sub in range(5):
        targets = [a.lerp(b, (sub+1)/5) for a,b in zip(old_rest,rest)]
        predicted = [targets[0].copy()]
        for i in range(1,len(rest)):
            acceleration = k*(targets[i]-current[i]) + Vector((0,0,-1.5))
            if profile == "flyaway":
                phase = 4*time + variation + i*.45
                acceleration += wind * (k*.004*math.sin(phase)*i/(len(rest)-1))
            if wet != "dry":
                if neighbor is not None:
                    acceleration += 190*(neighbor[min(i,len(neighbor)-1)]-current[i])
                for center,radius in spheres:
                    offset = current[i]-center
                    gap = offset.length-radius
                    if 0 < gap < .015:
                        acceleration -= 350*gap*offset.normalized()
                if wet == "underwater":
                    acceleration += Vector((0,0,1.35))
            velocity = (current[i]-previous[i])*math.exp(-h*damping*(1 if wet=="dry" else 2))
            predicted.append(current[i]+velocity+h*h*acceleration)
        # XPBD Lagrange multipliers persist across iterations within a substep.
        multipliers = [0.0]*len(lengths)
        alpha = conf.get("compliance",1e-7)/(h*h)
        for _ in range(5):
            for j,length in enumerate(lengths):
                edge = predicted[j+1]-predicted[j]
                if edge.length < 1e-9:
                    continue
                w0 = float(j != 0)
                dl = (length-edge.length-alpha*multipliers[j])/(1+w0+alpha)
                multipliers[j] += dl
                correction = dl*edge.normalized()
                predicted[j] -= w0*correction
                predicted[j+1] += correction
        # Bone lengths are invariant. Enforce angular limits then turn contacting rods tangent.
        for j,length in enumerate(lengths):
            root = predicted[j]
            axis = (targets[j+1]-targets[j]).normalized()
            direction = limit_direction((predicted[j+1]-root).normalized(), axis, math.radians(cap))
            if profile == "fringe":
                floor = max(-1., min(1., axis.dot(outward)))
                if direction.dot(outward) < floor:
                    lateral = direction - outward * direction.dot(outward)
                    if lateral.length < 1e-8:
                        lateral = outward.orthogonal()
                    direction = floor*outward + math.sqrt(1-floor*floor)*lateral.normalized()
            for center,radius in spheres:
                offset = center-root
                distance = offset.length
                along = min(length,max(0.,offset.dot(direction)))
                if distance <= radius or (along*direction-offset).length >= radius:
                    continue
                to_center = offset.normalized()
                tangent = direction-to_center*direction.dot(to_center)
                if tangent.length < 1e-8:
                    tangent = to_center.orthogonal()
                angle = math.asin(radius/distance)
                direction = math.cos(angle)*to_center + math.sin(angle)*tangent.normalized()
            predicted[j+1] = root+length*direction
        previous,current = current,predicted
    return previous,current


def make_guides(rig, item):
    obj = bpy.data.objects[item["mesh"]]
    parent = item["parent"]
    names = item["bones"]
    axis = Vector(item["root_to_tip"]).normalized()
    transform = rig.matrix_world.inverted() @ obj.matrix_world
    points = [transform @ v.co for v in obj.data.vertices]
    coords = [v.dot(axis) for v in points]
    low,high = min(coords),max(coords)
    if high-low <= 1e-6:
        raise ValueError(f"{obj.name}: invalid root-to-tip direction")
    weights = [(x-low)/(high-low) for x in coords]
    centers = []
    for i in range(len(names)+1):
        target = i/len(names)
        nearby = sorted(range(len(points)),key=lambda k:abs(weights[k]-target))[:max(2,len(points)//16)]
        if item["profile"] == "fringe":
            outward = Vector(item.get("outward", (0,-1,0)))
            nearby.sort(key=lambda k: points[k].dot(outward), reverse=True)
            nearby = nearby[:max(2,len(nearby)//4)]
        centers.append(sum((points[k] for k in nearby),Vector())/len(nearby))
    reuse = item.get("refit", False)
    if reuse and not all(n in rig.data.bones for n in names):
        raise ValueError(f"{obj.name}: cannot refit missing bones")
    if not reuse and any(n in rig.data.bones for n in names):
        raise ValueError(f"{obj.name}: guide names already in use")
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for i,name in enumerate(names):
        bone = rig.data.edit_bones[name] if reuse else rig.data.edit_bones.new(name)
        bone.parent = rig.data.edit_bones[parent if i==0 else names[i-1]]
        bone.head,bone.tail = centers[i:i+2]
        bone.use_connect = i>0
    bpy.ops.object.mode_set(mode="OBJECT")
    if reuse:
        return
    for group in list(obj.vertex_groups):
        if group.name in rig.data.bones:
            obj.vertex_groups.remove(group)
    groups = [obj.vertex_groups.new(name=n) for n in (parent,*names)]
    color = None
    if item["profile"]=="flyaway":
        color = obj.data.color_attributes.get("Root to tip") or obj.data.color_attributes.new(
            name="Root to tip",type="FLOAT_COLOR",domain="POINT")
    for i,t in enumerate(weights):
        if color:
            color.data[i].color = (t,t,t,1)
            t = color.data[i].color[0]
        weight = t*len(names)
        idx = min(len(names)-1,int(weight))
        groups[idx].add([i],1-(weight-idx),"REPLACE")
        groups[idx+1].add([i],weight-idx,"REPLACE")


def attach_surface_contact(obj, target, root_to_tip):
    """Project the distal surface out of a posed collider after bone deformation."""
    if obj == target or target.type != "MESH" or obj.type != "MESH":
        raise ValueError("surface contact requires distinct garment/hair and collider meshes")
    axis = Vector(root_to_tip).normalized()
    coords = [(obj.matrix_world @ v.co).dot(axis) for v in obj.data.vertices]
    lo, hi = min(coords), max(coords)
    if hi-lo < 1e-8:
        raise ValueError("surface contact requires a nonzero guide span")
    group_name = "ACG Distal Contact"
    group = obj.vertex_groups.get(group_name) or obj.vertex_groups.new(name=group_name)
    for i,position in enumerate(coords):
        weight = max(0.,min(1.,((position-lo)/(hi-lo)-.10)/.25))
        group.add([i],weight,"REPLACE")
    return _contact_modifier(obj, target, group_name)


def attach_exposed_strand_contact(obj, target, pinned_group, transition_width):
    """Protect exposed strand surfaces while preserving intentional scalp insertion in the fitting pose."""
    from mathutils.bvhtree import BVHTree

    if obj == target or obj.type != "MESH" or target.type != "MESH" or not math.isfinite(transition_width) or transition_width <= 0:
        raise ValueError("expected distinct mesh surfaces and a positive transition width")
    pins = obj.vertex_groups[pinned_group]
    deps = bpy.context.evaluated_depsgraph_get()
    head = target.evaluated_get(deps)
    head.data.calc_loop_triangles()
    tree = BVHTree.FromPolygons([head.matrix_world @ v.co for v in head.data.vertices],
                                [tuple(t.vertices) for t in head.data.loop_triangles], all_triangles=True)
    previous = [(m, m.show_viewport) for m in obj.modifiers
                if m.name in ("ACG Outer Surface Contact", "ACG Head Envelope")]
    try:
        for modifier, _ in previous:
            modifier.show_viewport = False
        bpy.context.view_layer.update()
        fitted = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        if len(fitted.data.vertices) != len(obj.data.vertices):
            raise ValueError(f"{obj.name}: contact weights require matching fitted topology")
        positions = [fitted.matrix_world @ v.co for v in fitted.data.vertices]
    finally:
        for modifier, visible in previous:
            modifier.show_viewport = visible
    name = "ACG Exposed Strand Contact"
    group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
    for source, position in zip(obj.data.vertices, positions):
        location, normal, _, _ = tree.find_nearest(position)
        signed = (position - location).dot(normal)
        fixed = any(w.group == pins.index and w.weight >= .99999 for w in source.groups)
        fraction = max(0., min(1., 1. + signed / transition_width))
        weight = 0. if fixed else fraction * fraction * (3. - 2. * fraction)
        group.add([source.index], weight, "REPLACE")
    return _contact_modifier(obj, target, name)


def outer_head_envelope(obj, head, group_name, reach, clearance):
    """Keep exposed hair outside the first head surface seen from beyond its silhouette."""
    from rigid_accessory_contact import ContactGraph
    if not 0 <= clearance < reach or not math.isfinite(reach):
        raise ValueError("head contact requires a finite probe longer than its clearance")
    group = obj.vertex_groups[group_name]
    previous = obj.modifiers.get("ACG Head Envelope")
    if previous and (previous.type != "NODES" or not previous.node_group.get("acg_head_envelope")):
        raise ValueError(f"{obj.name}: existing head envelope has an unexpected owner")
    graph = ContactGraph(obj, "ACG Head Envelope")
    graph.tree["acg_head_envelope"] = True
    surface = graph.info(head)
    position = graph.node("GeometryNodeInputPosition").outputs[0]
    outward = graph.vector("NORMALIZE", graph.vector("SUBTRACT", position, graph.center(surface)))
    ray = graph.node("GeometryNodeRaycast")
    graph.assign(ray.inputs["Target Geometry"], surface)
    graph.assign(ray.inputs["Source Position"], graph.vector("ADD", position, graph.vector("SCALE", outward, reach)))
    graph.assign(ray.inputs["Ray Direction"], graph.vector("SCALE", outward, -1.))
    ray.inputs["Ray Length"].default_value = reach + clearance
    depth = graph.node("ShaderNodeMath")
    depth.operation = "SUBTRACT"
    depth.inputs[0].default_value = reach + clearance
    graph.assign(depth.inputs[1], ray.outputs["Hit Distance"])
    weight = graph.node("GeometryNodeInputNamedAttribute")
    weight.data_type = "FLOAT"
    weight.inputs["Name"].default_value = group.name
    travel = graph.node("ShaderNodeMath")
    travel.operation = "MULTIPLY"
    graph.assign(travel.inputs[0], weight.outputs["Attribute"])
    graph.assign(travel.inputs[1], depth.outputs[0])
    move = graph.node("GeometryNodeSetPosition")
    graph.assign(move.inputs["Geometry"], graph.geo)
    graph.assign(move.inputs["Selection"], ray.outputs["Is Hit"])
    graph.assign(move.inputs["Offset"], graph.vector("SCALE", outward, travel.outputs[0]))
    graph.assign(graph.output, move.outputs[0])
    if previous:
        old_tree = previous.node_group
        obj.modifiers.remove(previous)
        if not old_tree.users:
            bpy.data.node_groups.remove(old_tree)
        graph.modifier.name = "ACG Head Envelope"
    return graph.modifier


def _contact_modifier(obj, target, group_name):
    name = "ACG Outer Surface Contact"
    mod = obj.modifiers.get(name) or obj.modifiers.new(name,"SHRINKWRAP")
    if mod.type != "SHRINKWRAP":
        raise ValueError(f"{obj.name}: {name} already in use")
    mod.target = target
    mod.wrap_method = "NEAREST_SURFACEPOINT"
    mod.wrap_mode = "OUTSIDE"
    mod.vertex_group = group_name
    mod.offset = 0.0005
    return mod


def bake(rig, spec):
    chains = spec["chains"]
    driven = {bone for item in chains for bone in item["bones"]}
    if len(driven) != sum(len(item["bones"]) for item in chains):
        raise ValueError("each driven bone must belong to one guide")
    for name in spec.get("static", []):
        obj = bpy.data.objects[name]
        if any(group.name in driven for group in obj.vertex_groups):
            raise ValueError(f"{name}: fixed scalp region is bound to a dynamic guide")
    for item in chains:
        if item.get("root_to_tip"):
            make_guides(rig,item)
    for item in chains:
        contact = item.get("surface_contact")
        if isinstance(contact, dict):
            obj = bpy.data.objects[item["mesh"]]
            mod = attach_exposed_strand_contact(obj, bpy.data.objects[contact["target"]],
                                                contact["pinned_group"], contact["transition_width"])
            mod.offset = contact["clearance"]
            if "envelope_reach" in contact:
                outer_head_envelope(obj, mod.target, mod.vertex_group, contact["envelope_reach"], mod.offset)
        elif contact:
            attach_surface_contact(bpy.data.objects[item["mesh"]], bpy.data.objects[contact],
                                   item["root_to_tip"])
        chain = [rig.data.bones[name] for name in item["bones"]]
        if not chain[0].parent or any(b.parent != a for a,b in zip(chain,chain[1:])):
            raise ValueError(f"{chain[0].name}: guide requires a rooted parent-child chain")
    bindings = clip_bindings([rig],True)
    clips = {a.name:a for a in bindings}
    scene = bpy.context.scene
    dt = scene.render.fps_base/scene.render.fps
    for clip in spec["clips"]:
        action = clips[clip]
        rig.animation_data.action = action
        rig.animation_data.action_slot = bindings[action][rig]
        states = {}
        last_q = {}
        for frame in range(math.floor(action.frame_range[0]),math.ceil(action.frame_range[1])+1):
            scene.frame_set(frame)
            for item in chains:
                names = item["bones"]
                first = rig.pose.bones[names[0]]
                parent = first.parent
                world = rig.matrix_world @ parent.matrix @ parent.bone.matrix_local.inverted()
                bones = [rig.data.bones[n] for n in names]
                rest = [world @ b.head_local for b in bones]+[world @ bones[-1].tail_local]
                spheres = []
                for key in item["contacts"]:
                    sphere = spec["spheres"][key]
                    anchor = rig.pose.bones[sphere["bone"]]
                    pose = rig.matrix_world @ anchor.matrix @ anchor.bone.matrix_local.inverted()
                    spheres.append((pose @ Vector(sphere["center"]),sphere["radius"]+item.get("radius",.002)))
                prev,cur,old = states.get(names[0],(rest,rest,rest))
                outward = (world.to_3x3() @ Vector(item.get("outward",(0,-1,0)))).normalized()
                neighbor = states.get(item.get("clump_to"))
                prev,cur = solve(prev,cur,old,rest,spheres,outward,item,dt,frame*dt,
                                 Vector(spec.get("wind",(1,0,0))),neighbor[1] if neighbor else None)
                states[names[0]] = prev,cur,rest
                parent_turn = Quaternion()
                for i,bone in enumerate(bones):
                    basis = (world @ bone.matrix_local).to_quaternion()
                    turn = (rest[i+1]-rest[i]).rotation_difference(cur[i+1]-cur[i])
                    q = basis.inverted() @ parent_turn.inverted() @ turn @ basis
                    if bone.name in last_q:
                        q.make_compatible(last_q[bone.name])
                    last_q[bone.name] = q.copy()
                    pb = rig.pose.bones[bone.name]
                    pb.rotation_mode = "QUATERNION"
                    pb.rotation_quaternion = q
                    pb.keyframe_insert("rotation_quaternion",frame=frame,group=bone.name)
                    parent_turn = turn
        print("BAKED",clip,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    output=args.output.resolve()
    if output.exists() or output.suffix.lower()!=".blend":
        parser.error("choose a new .blend output")
    spec=json.loads(args.spec.read_text(encoding="utf-8-sig"))
    roots = set()
    for item in spec["chains"]:
        if item.get("clump_to") and item["clump_to"] not in roots:
            raise ValueError("clump_to must reference a preceding guide chain")
        if item["bones"][0] in roots or not -1 < item.get("variation", 0) < 1:
            raise ValueError("guide roots must be unique and variation between -1 and 1")
        roots.add(item["bones"][0])
        if item["profile"] not in PROFILES or not item["contacts"]:
            raise ValueError(f"invalid chain {item}")
        if item["profile"]=="fringe" and len(item["bones"]) not in (2,3):
            raise ValueError("fringe needs two or three guide bones")
        if item.get("water","dry") not in ("dry","wet","underwater"):
            raise ValueError("unknown water setting")
    rig=bpy.data.objects[spec["rig"]]
    anim=rig.animation_data
    old_action,old_slot,old_nla=anim.action,anim.action_slot,anim.use_nla
    scene=bpy.context.scene
    frame=scene.frame_current
    disabled=[m for o in scene.objects for m in o.modifiers if m.show_viewport
              and (m.type=="CLOTH" or m.name=="ACG Garment Dynamics")]
    for m in disabled:
        m.show_viewport=False
    bake(rig,spec)
    anim.action=old_action
    if old_slot:
        anim.action_slot=old_slot
    anim.use_nla=old_nla
    for m in disabled:
        m.show_viewport=True
    scene.frame_set(frame)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))


if __name__=="__main__":
    main()