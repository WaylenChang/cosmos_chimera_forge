"""Matched root-relative shoulder, lining and opening views with the live renderer."""

import base64
import json
import sys
from pathlib import Path
from measure328 import read, run
import stage426 as stage

PLAN = [["walk", 34], ["run", 34]]
VIEWS = """
     const canvas=renderer.domElement, width=canvas.width, height=canvas.height;
     const focus=new THREE.Vector3().setFromMatrixPosition(v.bones.get("Hips").matrixWorld);
     focus.y+=.24;
     const eye=new THREE.OrthographicCamera(-.625,.625,.625*height/width,-.625*height/width,.01,12);
     renderer.setScissorTest(false);
     renderer.setViewport(0,0,width,height);
     renderer.clear();
     const undo=[], mouth=asset.limitMouth&&prepareMouthDraw(v);
     try {
      for(const entry of v.meshes){
       const restore=prepareMorphDraw(entry);
       if(restore) undo.push(restore);
      }
      v.clone.traverseVisible(style416);
      renderer.setScissorTest(true);
      for(const [slot,theta] of [0,Math.PI/2,Math.PI,-Math.PI/2].entries()){
       const x=(slot%2)*width/2,y=(slot<2?1:0)*height/2;
       renderer.setScissor(x,y,width/2,height/2);
       renderer.setViewport(x,y,width/2,height/2);
       eye.position.set(3*Math.sin(theta),-.21,3*Math.cos(theta)).add(focus);
       eye.lookAt(focus);
       eye.updateMatrixWorld();
       renderer.render(v.scene,eye);
      }
      images.push(canvas.toDataURL('image/png'));
     } finally {
      for(const restore of undo)restore();
      if(mouth)mouth();
      renderer.setScissorTest(false);
      renderer.setViewport(0,0,width,height);
     }
"""


def capture(room):
    def script(code, probe, out):
        expr = (
            probe[: probe.index(" const plan=")]
            + " const plan="
            + json.dumps(PLAN)
            + ";\n"
            + probe[probe.index(" const snapshots=") :]
        )
        a = expr.index("    if([0,3,n,")
        b = expr.index("    }", expr.index("images.push", a))
        expr = (
            expr[:a]
            + "    if([0,1,5,12,16,20,23,33,34].includes(j)){\n"
            + VIEWS
            + expr[b:]
        )
        return code.replace(json.dumps(probe), json.dumps(expr)).replace(
            "fs.writeFileSync(process.env.OUT+'/result.json'",
            "if(failure)throw failure;fs.writeFileSync(process.env.OUT+'/result.json'",
        )

    folder = run(True, True, room.ROOM, False, script)
    print(folder, flush=True)
    assert read(folder, "served")["studio.js"] == room.release.digest(
        room.ROOM / "studio.js"
    )
    data = read(folder, "result")
    for snap, img in zip(
        [s for s in data["snapshots"] if s["j"] in (0, 1, 5, 12, 16, 20, 23, 33, 34)],
        data["images"],
        strict=True,
    ):
        (folder / (snap["clip"] + "-" + str(snap["j"]) + ".png")).write_bytes(
            base64.b64decode(img.split(",")[1])
        )
    return folder, data["snapshots"]


def fixed_page(base, trial):
    """Reuse the gait comparison with the same 35-step metric labels."""
    page = (stage.ROOM / "compare426.html").read_text(encoding="utf8")
    start = page.index("const data=") + len("const data=")
    end = page.index(";\nconst $=", start)
    data = json.loads(page[start:end])
    for row, folder in zip(data, (base, trial), strict=True):
        original = stage.ROOM / row[2]
        assert read(original, "served") == read(folder, "served")
        assert read(original, "mount") == read(folder, "mount")
        for a, b in zip(
            read(original, "result")["snapshots"],
            read(folder, "result")["snapshots"],
            strict=True,
        ):
            assert all(
                a[k] == b[k] for k in ("j", "clock", "phase", "clip", "bones", "loads")
            )
        row[2] = f"../{folder.parent.name}/{folder.name}"
    page = page[:start] + json.dumps(data, ensure_ascii=False) + page[end:]
    for a, b in (
        ("0,5,6,8,12,15,16,21,22,26", "0,1,5,12,16,20,23,33,34"),
        ('max="10" value="1"', 'max="8" value="2"'),
        ("index===10", "index===8"),
        ("11 張實拍截圖", "9 張四視角截圖"),
        ("垂袖開合", "垂袖開合 · 固定視角"),
        ("567/663", "1/1"),
    ):
        assert a in page
        page = page.replace(a, b)
    (stage.ROOM / "fixed426.html").write_text(page, encoding="utf8")


if __name__ == "__main__" and sys.argv[1:]:
    trial = stage.ROOM / sys.argv[1]
    fixed_page(Path(read(trial, "reference")["reference"]), trial)
elif __name__ == "__main__":
    base, before = capture(stage.base)
    trial, after = capture(stage)
    for a, b in zip(before, after, strict=True):
        assert all(
            a[k] == b[k] for k in ("clip", "j", "phase", "clock", "loads", "bones")
        )
    (trial / "reference.json").write_text(
        json.dumps({"reference": str(base), "matched": len(after)})
    )
    fixed_page(base, trial)
