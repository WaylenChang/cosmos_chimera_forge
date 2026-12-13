"""Match the triangulation of offset shells without replacing vertices or UV seams."""
import numpy as np


def shell_permutation(faces, layer_size, *, keep_inner=True, preserve_faces=()):
    """Return a loop permutation for paired oppositely wound quad layers.

    Two copies of each surface vertex occupy [0, n) and [n, 2n).
    Excluding either face preserves the whole pair.
    Rims joining the layers keep their original corners. Each face preserves
    its winding. This controls the default split, not a renderer's tessellation.
    """
    f = np.asarray(faces)
    if (not isinstance(layer_size, int) or layer_size < 4 or f.ndim != 2
            or f.shape[1] != 4 or f.dtype.kind not in "iu" or not len(f)
            or f.min() < 0 or f.max() >= 2*layer_size
            or (np.diff(np.sort(f, axis=1), axis=1) == 0).any()):
        raise ValueError("expected valid paired shell quads")
    rings = [{}, {}]
    for i, face in enumerate(f):
        side = face >= layer_size
        if side.any() and not side.all():
            continue
        layer = rings[int(side[0])]
        key = tuple(sorted(face % layer_size))
        if key in layer:
            raise ValueError("duplicate shell face")
        layer[key] = i
    if not rings[0] or rings[0].keys() != rings[1].keys():
        raise ValueError("incomplete paired surfaces")
    preserve = set(preserve_faces)
    if any(not isinstance(i, (int, np.integer)) or not 0 <= i < len(f) for i in preserve):
        raise ValueError("invalid face exclusion")
    order = np.arange(f.size).reshape(f.shape)
    for key, outer in rings[0].items():
        inner = rings[1][key]
        a = f[outer]
        b = f[inner] % layer_size
        j = int(np.argmax(b == a[0]))
        if not np.array_equal(a, b[(j - np.arange(4)) % 4]):
            raise ValueError("inner winding does not oppose outer winding")
        if j % 2 and not preserve.intersection((inner, outer)):
            index = outer if keep_inner else inner
            order[index] = np.roll(order[index], -1)
    return order.ravel()


def corner_arrays(mesh):
    if mesh.has_custom_normals or any(len(p.vertices) != 4 for p in mesh.polygons):
        raise ValueError("only quad meshes without custom normals are supported")
    fields = {"FLOAT2": ("vector", "f4", 2), "BOOLEAN": ("value", "bool", 1),
              "INT": ("value", "i4", 1), "FLOAT": ("value", "f4", 1)}
    data = {}
    for attr in mesh.attributes:
        if attr.domain != "CORNER":
            continue
        if attr.data_type not in fields:
            raise ValueError(f"unsupported corner data on {attr.name}")
        key, dtype, width = fields[attr.data_type]
        array = np.empty((len(mesh.loops), width), dtype=dtype)
        attr.data.foreach_get(key, array.ravel())
        data[attr.name] = key, array
    return data


def align_shell(mesh, *, keep_inner=True, preserve_faces=()):
    """Apply to an isolated Blender object-mode mesh. Returns changed face count."""
    if mesh.is_editmode or len(mesh.vertices) % 2:
        raise ValueError("expected two equal layers in object mode")
    arrays = corner_arrays(mesh)
    faces = arrays[".corner_vert"][1].reshape(-1, 4)
    if ".corner_edge" not in arrays:
        raise ValueError("missing corner edges")
    order = shell_permutation(faces, len(mesh.vertices)//2, keep_inner=keep_inner,
                              preserve_faces=preserve_faces)
    count = int(np.count_nonzero(order != np.arange(order.size)) // 4)
    if count:
        for name, (key, values) in arrays.items():
            mesh.attributes[name].data.foreach_set(key, values[order].ravel())
        mesh.update()
        check = corner_arrays(mesh)
        for name, (key, values) in arrays.items():
            if not np.array_equal(check[name][1], values[order]):
                raise ValueError(f"corner readback mismatch on {name}")
    return count


def clearance_bounds(quads, nearest):
    """Lower bound on distance from either triangulation to the sampled surface.

    Supply evaluated corner coordinates [face, 4, 3] and a function taking
    one point and returning the Euclidean distance to the closest triangle
    in the same frame and units. A negative bound is inconclusive. A positive
    bound only applies at this pose and cannot rule out being inside a solid.
    """
    points = np.asarray(quads, dtype=float)
    if (points.ndim != 3 or points.shape[1:] != (4, 3) or not len(points)
            or not np.isfinite(points).all()):
        raise ValueError("expected finite coordinates of evaluated quads")
    centers = points.mean(axis=1)
    # The bounding ball is convex, so contains both possible diagonal splits.
    radii = np.linalg.norm(points - centers[:, None], axis=2).max(axis=1)
    distances = np.asarray([nearest(point) for point in centers], dtype=float)
    if (distances.shape != radii.shape or not np.isfinite(distances).all()
            or np.any(distances < 0) or not np.isfinite(radii).all()):
        raise ValueError("invalid nearest-surface distance or face radius")
    return distances - radii


def protected_faces(face_ids, bounds, margin):
    """Return original face IDs without demonstrated clearance in every sample."""
    ids = np.asarray(face_ids)
    values = np.asarray(bounds, dtype=float)
    if (ids.ndim != 1 or not len(ids) or ids.dtype.kind not in "iu"
            or np.any(ids < 0) or len(np.unique(ids)) != len(ids)
            or values.ndim != 2 or not len(values) or values.shape[1] != len(ids)
            or not np.isfinite(values).all() or not np.isfinite(margin) or margin < 0):
        raise ValueError("invalid sampled face clearances")
    return ids[values.min(axis=0) <= margin].tolist()
