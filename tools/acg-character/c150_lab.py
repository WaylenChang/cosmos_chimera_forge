"""Mount the selected fitting study without modifying hardlinked release assets."""

import hashlib
import zipfile
import runpy

from amemori_earrings import fit_earrings
from amemori_hair import refine
from amemori_trim import fit_trim


def mount(files, lab, root):
    d = root / ".local/ag03lab"
    if not (d / "actor.glb").exists():
        runpy.run_path(str(lab / "merge_c150.py"))
    for name, expected in {
        "actor.glb": "58babec63b3e23bfd2985bbb4a5b350e76da81fdae2fab02da1fcc7650cd687a",
        "gear.zip": "2d1d52d51309fa95e7226722d710b85d958f6eba980e8acdf750e8c5f9e365d6",
    }.items():
        with (d / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected C150 input: {name}")
    with zipfile.ZipFile(d / "gear.zip") as z:
        files["/amemori_sumiha-astra_fit.glb"] = d / "actor.glb"
        for p in z.namelist():
            name = p.split("/")[-1]
            if "/release/" in p and name.endswith("t1.v0_lod0.glb"):
                route = "/ag03/" + name.split(".")[1] + ".glb"
            elif "/action_tools/" in p and "/shared/" + name in files:
                route = "/shared/" + name
            else:
                continue
            files[route] = d / name
            (d / name).write_bytes(z.read(p))
        s = files["/studio.js"].read_text(encoding="utf8")
        marker = "kit[k]=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.58,side:THREE.DoubleSide}));"
        if marker not in s or "new THREE.GLTFLoader().loadAsync('/shared/'" not in s:
            raise ValueError("828C equipment hooks changed")
        s = s.replace(marker, marker + "agMount(kit[k],k,key);").replace(
            "new THREE.GLTFLoader().loadAsync('/shared/'",
            "agLoader().loadAsync('/shared/'",
        )
        files["/studio.js"] = d / "studio.js"
        s = (
            (d / "package/meshopt_decoder.js").read_text()
            + "\n"
            + (lab / "gear.js").read_text(encoding="utf8")
            + "\n"
            + s
            + (lab / "lab-title.js").read_text(encoding="utf8")
        )
        a = s.index(
            "   for(let i=0;i<uv.count;i++)",
            s.index("throw Error('Sleeve topology drift')"),
        )
        b = s.index("  // Bind each printed motif", a)
        s = s[:a] + "   q.binding=g;\n  }\n" + s[b:]
        files["/studio.js"].write_text(
            release_label(fit_trim(fit_earrings(refine(s)), lab)), encoding="utf8"
        )


def release_label(player):
    # Only the mounted character changes selection. Keep the combat control intact.
    return player.replace("雨森 C150 · AG-03", "雨森 Release C153 · AG-03").replace(
        "Release 828C · 雨森 戰鬥循環", "Release C153 · 雨森 · 828C 戰鬥"
    )
