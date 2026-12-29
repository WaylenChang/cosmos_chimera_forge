"""Extract the project two-hand hammer only, using Blender in background mode."""

from pathlib import Path
import json
from hashlib import sha256
import bpy
import numpy as np

src = Path(
    "G:/我的雲端硬碟/project/cosmos_chimera_forge/objects/objects_hafted/Hafted/Hammer/Hammer.fbx"
)
out = Path(__file__).resolve().parents[2] / "Art/_incoming/motion493"
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=str(src))
meshes = {}
for i, o in enumerate(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    mesh = o.data
    p = np.array([tuple(o.matrix_world @ v.co) for v in mesh.vertices])
    mesh.calc_loop_triangles()
    ix = np.array([tuple(tr.vertices) for tr in mesh.loop_triangles], dtype=int)
    c = np.array([tuple(m.diffuse_color[:3]) for m in mesh.materials])
    print(
        i,
        o.name,
        p.shape,
        p.min(0).round(4),
        p.max(0).round(4),
        len(c),
        len(mesh.color_attributes),
    )
    if not len(c):
        c = np.array([[0.15, 0.18, 0.2]])
    cols = c[[tr.material_index for tr in mesh.loop_triangles]]
    if mesh.color_attributes:
        attr = mesh.color_attributes[0]
        values = np.array([v.color[:3] for v in attr.data])
        cols = np.array(
            [
                values[list(tr.loops if attr.domain == "CORNER" else tr.vertices)].mean(
                    0
                )
                for tr in mesh.loop_triangles
            ]
        )
    meshes[o.name] = (p, ix, cols)
np.savez_compressed(
    out / "fbx.npz",
    **{
        str(i) + k: v
        for i, values in enumerate(meshes.values())
        for k, v in zip("pic", values)
    },
)
(out / "fbx.json").write_text(
    json.dumps(
        dict(
            source=src.as_posix(),
            sha256=sha256(src.read_bytes()).hexdigest(),
            meshes=list(meshes),
        ),
        indent=2,
    ),
    encoding="utf8",
)
