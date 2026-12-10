"""Geometry Nodes contact for a rigid accessory worn outside another mesh."""
import math

import bpy


class ContactGraph:
    def __init__(self, owner, label):
        self.tree = bpy.data.node_groups.new(label, 'GeometryNodeTree')
        for direction in ('INPUT', 'OUTPUT'):
            self.tree.interface.new_socket(name='Geometry', in_out=direction, socket_type='NodeSocketGeometry')
        self.geo = self.node('NodeGroupInput').outputs['Geometry']
        self.output = self.node('NodeGroupOutput').inputs['Geometry']
        self.modifier = owner.modifiers.new(label, 'NODES')
        self.modifier.node_group = self.tree

    def node(self, kind):
        return self.tree.nodes.new(kind)

    def assign(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def vector(self, operation, first, second=None):
        node = self.node('ShaderNodeVectorMath')
        node.operation = operation
        self.assign(node.inputs[0], first)
        if second is not None:
            self.assign(node.inputs['Scale'] if operation == 'SCALE' else node.inputs[1], second)
        return node.outputs['Value' if operation == 'DOT_PRODUCT' else 'Vector']

    def info(self, obj):
        node = self.node('GeometryNodeObjectInfo')
        node.transform_space = 'RELATIVE'
        node.inputs['Object'].default_value = obj
        return node.outputs['Geometry']

    def center(self, geometry):
        box = self.node('GeometryNodeBoundBox')
        self.assign(box.inputs['Geometry'], geometry)
        return self.vector('SCALE', self.vector('ADD', box.outputs['Min'], box.outputs['Max']), .5)


def exterior_rigid_contact(owner, support, reach, clearance):
    """Use a directional contact envelope for a rigid piece mounted on the exterior."""
    if (owner.type != 'MESH' or support.type != 'MESH' or owner == support
            or not math.isfinite(reach) or not math.isfinite(clearance)
            or reach <= clearance or clearance < 0):
        raise ValueError('Supply distinct exterior meshes and a positive casting distance above the clearance')
    if any(m.type == 'NODES' and m.node_group and m.node_group.get('acg_support')
           for m in owner.modifiers):
        raise ValueError(f'{owner.name} already has an exterior equipment contact')
    from garment_physics import validate_contacts
    validate_contacts(owner, [support])
    g = ContactGraph(owner, 'Exterior equipment contact')
    target = g.info(support)
    axis = g.vector('NORMALIZE', g.vector('SUBTRACT', g.center(g.geo), g.center(target)))
    pos = g.node('GeometryNodeInputPosition').outputs[0]
    ray = g.node('GeometryNodeRaycast')
    g.assign(ray.inputs['Target Geometry'], target)
    g.assign(ray.inputs['Source Position'], g.vector('ADD', pos, g.vector('SCALE', axis, reach)))
    g.assign(ray.inputs['Ray Direction'], g.vector('SCALE', axis, -1.0))
    ray.inputs['Ray Length'].default_value = 2 * reach
    depth = g.node('ShaderNodeMath')
    depth.operation = 'SUBTRACT'
    depth.inputs[0].default_value = reach + clearance
    g.assign(depth.inputs[1], ray.outputs['Hit Distance'])
    extent = g.node('GeometryNodeAttributeStatistic')
    extent.data_type = 'FLOAT'
    extent.domain = 'POINT'
    # Sample face interiors and edges where a pointed support can pass between original vertices.
    probe = g.node('GeometryNodeSubdivideMesh')
    probe.inputs['Level'].default_value = 1
    g.assign(probe.inputs['Mesh'], g.geo)
    g.assign(extent.inputs['Geometry'], probe.outputs['Mesh'])
    g.assign(extent.inputs['Selection'], ray.outputs['Is Hit'])
    g.assign(extent.inputs['Attribute'], depth.outputs[0])
    travel = g.node('ShaderNodeMath')
    travel.operation = 'MAXIMUM'
    g.assign(travel.inputs[0], extent.outputs['Max'])
    travel.inputs[1].default_value = 0
    offset = g.vector('SCALE', axis, travel.outputs[0])
    return _apply_rigid_offset(g, support, offset)


def _apply_rigid_offset(g, support, offset):
    stamp = g.node('GeometryNodeStoreNamedAttribute')
    stamp.data_type = 'FLOAT_VECTOR'
    stamp.domain = 'POINT'
    stamp.inputs['Name'].default_value = 'acg_rigid_displacement'
    g.assign(stamp.inputs['Geometry'], g.geo)
    g.assign(stamp.inputs['Value'], offset)
    move = g.node('GeometryNodeSetPosition')
    g.assign(move.inputs['Geometry'], stamp.outputs[0])
    g.assign(move.inputs['Offset'], offset)
    g.assign(g.output, move.outputs[0])
    g.tree['acg_support'] = support
    return g.modifier


def separate_rigid_mount(owner, support, clearance):
    """Keep a convex rigid mount outside a fixed attachment along their line of centres."""
    if (owner.type != 'MESH' or support.type != 'MESH' or owner == support
            or not math.isfinite(clearance) or clearance < 0):
        raise ValueError('Expected distinct meshes and a finite nonnegative clearance')
    if any(m.type == 'NODES' and m.node_group and m.node_group.get('acg_support')
           for m in owner.modifiers):
        raise ValueError(f'{owner.name} already has an equipment contact')
    from garment_physics import validate_contacts
    validate_contacts(owner, [support])
    g = ContactGraph(owner, 'Rigid mount clearance')
    target = g.info(support)
    axis = g.vector('NORMALIZE', g.vector('SUBTRACT', g.center(g.geo), g.center(target)))
    position = g.node('GeometryNodeInputPosition').outputs[0]
    projection = g.vector('DOT_PRODUCT', position, axis)

    def extent(mesh, output):
        stat = g.node('GeometryNodeAttributeStatistic')
        g.assign(stat.inputs['Geometry'], mesh)
        g.assign(stat.inputs['Attribute'], projection)
        return stat.outputs[output]

    def scalar(operation, left, right):
        node = g.node('ShaderNodeMath')
        node.operation = operation
        g.assign(node.inputs[0], left)
        g.assign(node.inputs[1], right)
        return node.outputs[0]

    overlap = scalar('SUBTRACT', extent(target, 'Max'), extent(g.geo, 'Min'))
    travel = scalar('MAXIMUM', 0., scalar('ADD', clearance, overlap))
    mod = _apply_rigid_offset(g, support, g.vector('SCALE', axis, travel))
    # Cloth must see the corrected surface when the mount is also a collider.
    collider = next((m for m in owner.modifiers if m.type == 'COLLISION' or
                     (m.type == 'NODES' and m.node_group and m.node_group.get('acg_body_collider'))), None)
    if collider:
        stack = list(owner.modifiers)
        owner.modifiers.move(stack.index(mod), stack.index(collider))
    return mod


def follow_rigid_contact(strap, owner, attachment_weight=None):
    """Move the strap's free end with its load. Both meshes use the same object axes and scale."""
    if ((attachment_weight is not None and attachment_weight not in strap.vertex_groups)
            or strap.matrix_world.to_3x3() != owner.matrix_world.to_3x3()):
        raise ValueError('Check attachment weights and object axes')
    from garment_physics import validate_contacts
    validate_contacts(strap, [owner])
    g = ContactGraph(strap, 'Follow equipment contact')
    g.tree['acg_follow_owner'] = owner
    displacement = g.node('GeometryNodeInputNamedAttribute')
    displacement.data_type = 'FLOAT_VECTOR'
    displacement.inputs['Name'].default_value = 'acg_rigid_displacement'
    sample = g.node('GeometryNodeSampleIndex')
    sample.data_type = 'FLOAT_VECTOR'
    g.assign(sample.inputs['Geometry'], g.info(owner))
    g.assign(sample.inputs['Value'], displacement.outputs['Attribute'])
    factor = 1.0
    if attachment_weight is not None:
        weight = g.node('GeometryNodeInputNamedAttribute')
        weight.data_type = 'FLOAT'
        weight.inputs['Name'].default_value = attachment_weight
        factor = weight.outputs['Attribute']
    move = g.node('GeometryNodeSetPosition')
    g.assign(move.inputs['Geometry'], g.geo)
    g.assign(move.inputs['Offset'], g.vector('SCALE', sample.outputs['Value'], factor))
    g.assign(g.output, move.outputs[0])
    return g.modifier


