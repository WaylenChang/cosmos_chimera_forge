"""Surface contact checks for closed, outward-facing static Blender meshes."""
from collections import defaultdict

import bpy
from mathutils.bvhtree import BVHTree


def inward(tree, point):
    """Positive distance means the query lies inside the nearest oriented surface."""
    hit, normal, _, distance = tree.find_nearest(point)
    return distance if (hit - point).dot(normal) > 0 else -distance


def shells(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.data
    vertices = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    parents = list(range(len(vertices)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for edge in mesh.edges:
        a, b = edge.vertices
        parents[root(a)] = root(b)
    faces = defaultdict(list)
    for poly in mesh.polygons:
        faces[root(poly.vertices[0])].append(tuple(poly.vertices))
    if len(faces) != len({root(i) for i in range(len(vertices))}) or not faces:
        raise ValueError(f'{obj.name}: empty mesh or loose vertices')
    result = []
    for polygons in faces.values():
        ids = sorted({i for face in polygons for i in face})
        points = [vertices[i] for i in ids]
        bounds = [(min(p[k] for p in points), max(p[k] for p in points)) for k in range(3)]
        tree = BVHTree.FromPolygons(vertices, polygons)
        result.append((points, tree, bounds))
    return result


def contact(first, second):
    points_a, tree_a, box_a = first
    points_b, tree_b, box_b = second
    if any(a[1] < b[0] or b[1] < a[0] for a, b in zip(box_a, box_b)):
        return False
    if tree_a.overlap(tree_b):
        return True
    # A small insert can sit completely inside a closed socket.
    return inward(tree_a, points_b[0]) > 0 or inward(tree_b, points_a[0]) > 0


class Assembly:
    """Cache one evaluated pose. Recreate after any geometry or transform change."""

    def __init__(self, objects):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        self.geometry = {}
        for obj in objects:
            for index, shell in enumerate(shells(obj, depsgraph)):
                self.geometry[obj.name, index] = shell
        self.graph = {key: set() for key in self.geometry}
        keys = list(self.geometry)
        for i, key in enumerate(keys):
            for other in keys[:i]:
                if contact(self.geometry[key], self.geometry[other]):
                    self.graph[key].add(other)
                    self.graph[other].add(key)

    def disconnected(self, visible_names, body):
        active = {key for key in self.graph if key[0] in visible_names}
        if (body, 0) not in active:
            raise ValueError(f'Missing visible body root: {body}')
        reached = set()
        queue = [(body, 0)]
        while queue:
            key = queue.pop()
            if key not in reached:
                reached.add(key)
                queue.extend((self.graph[key] & active) - reached)
        return sorted(active - reached)

    def touches(self, child, host):
        return any(other[0] == host for key in self.graph if key[0] == child
                   for other in self.graph[key])

    def root_depths(self, child, host, select):
        """select(points) returns mounting samples in world space; units are Blender units."""
        points = [p for key, (verts, _, _) in self.geometry.items() if key[0] == child for p in verts]
        hosts = [tree for key, (_, tree, _) in self.geometry.items() if key[0] == host]
        samples = list(select(points))
        if not samples or not hosts:
            raise ValueError(f'Empty mount or missing host: {child} -> {host}')
        return sorted(max(inward(tree, p) for tree in hosts) for p in samples)


def fit_between_surfaces(rest, points, triangles, barriers, outward, mobility, *,
                         radius=.012, clearance=.001, iterations=24):
    """Fit an evaluated cloth patch in metres and return (positions, remaining face pairs).

    Barriers are (BVHTree, side) pairs. Use 'normal' for an oriented body surface,
    'outside' for an inner layer and 'inside' for the outer garment. The per-vertex
    outward field is expressed in posed world space. Zero mobility pins a vertex.
    This measures intersecting triangles; enclosed shells need a separate depth test.
    """
    import numpy as np
    from mathutils.kdtree import KDTree

    rest, points, outward = (np.asarray(x, dtype=float) for x in (rest, points, outward))
    mobility = np.asarray(mobility, dtype=float)
    triangles = np.asarray(triangles)
    barriers = tuple(barriers)
    if (points.ndim != 2 or points.shape[1] != 3 or not len(points)
            or rest.shape != points.shape or outward.shape != points.shape
            or mobility.shape != (len(points),)
            or not all(np.isfinite(x).all() for x in (rest, points, outward, mobility))
            or np.any((mobility < 0) | (mobility > 1))):
        raise ValueError("Invalid rest coordinates, posed coordinates, outward field or mobility")
    if (triangles.ndim != 2 or triangles.shape[1] != 3 or not len(triangles)
            or not np.issubdtype(triangles.dtype, np.integer)
            or triangles.min() < 0 or triangles.max() >= len(points)):
        raise ValueError("Expected nonempty indexed triangles")
    if (not barriers or any(side not in ('normal', 'outside', 'inside') for _, side in barriers)
            or not 0 < clearance < radius or not np.isfinite(radius)
            or not isinstance(iterations, int) or iterations < 0):
        raise ValueError("Invalid contact barriers, dimensions or iteration limit")

    neighbors = KDTree(len(rest))
    for index, position in enumerate(rest):
        neighbors.insert(position, index)
    neighbors.balance()
    posed = points.copy()
    best_points, best_counts = posed.copy(), None
    for iteration in range(iterations + 1):
        cloth = BVHTree.FromPolygons(posed, triangles, all_triangles=True)
        contacts = [cloth.overlap(tree) for tree, _ in barriers]
        counts = tuple(map(len, contacts))
        if best_counts is None or sum(counts) < sum(best_counts):
            best_points, best_counts = posed.copy(), counts
        if not any(counts) or iteration == iterations:
            break
        offsets = np.zeros_like(posed)
        weights = np.zeros(len(posed))
        for (tree, side), pairs in zip(barriers, contacts):
            if not pairs:
                continue
            for vertex in np.unique(triangles[np.asarray(pairs)[:, 0]]):
                hit, normal, _, _ = tree.find_nearest(posed[vertex])
                direction = np.asarray(normal)
                # The lining and the visible fabric can have opposite winding.
                if side != 'normal' and ((direction @ outward[vertex] > 0) != (side == 'outside')):
                    direction = -direction
                gap = (posed[vertex] - np.asarray(hit)) @ direction
                step = np.clip(clearance - gap, .3 * clearance, 3 * clearance)
                for _, adjacent, distance in neighbors.find_range(rest[vertex], radius):
                    weight = (1 - (distance / radius) ** 2) ** 2
                    offsets[adjacent] += weight * step * direction
                    weights[adjacent] += weight
        posed += offsets * (mobility / np.maximum(weights, 1))[:, None]
    return best_points, best_counts
