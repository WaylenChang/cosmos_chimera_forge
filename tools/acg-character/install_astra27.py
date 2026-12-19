"""Reproduce Review27 on a fresh Review25 stage, without editing the control."""
import argparse
from pathlib import Path

from install_astra26 import ROOM, install, require, studio


def extend(source):
    hooks = [
        (" const disposeViews=clearViews;", (ROOM / "garments27.js").read_text(encoding="utf8")
         + "\n const disposeViews=clearViews;"),
        (" return {parts,streams};", " return {parts,streams,tailor:tailor27(view,role,parts,streams)};"),
        (" state.clip=view.clip;", " const elapsed=state.clip===view.clip&&dt>=0&&dt<=.16?dt:-1;\n state.clip=view.clip;"),
        ("function release26(view){", "function release26(view){\n view.fabric26?.tailor.dispose();"),
        ("if(key==='pack'||!mesh.visible)continue;", "if(key==='pack'||!mesh.visible||sown27(mesh))continue;"),
        ("   // Carry the opening", "   if(state.tailor.dress(mesh))continue;\n   // Carry the opening"),
        (" const v=new V(),delta=new V();", " state.tailor.step(elapsed);\n const v=new V(),delta=new V();"),
        ("髮束與布料 26", "臂章與軟布料 27"),
    ]
    for old, new in hooks:
        require(source.count(old) == 1, f"Unexpected studio hook {old}")
        source = source.replace(old, new)
    return source


def build(folder):
    target = folder / "studio.js"
    overlay = extend(studio(target.read_text(encoding="utf8")))
    install(folder)
    runner = (folder / "test26.cjs").read_text(encoding="utf8")
    probe = "check-garments27.js"
    with (folder / probe).open("x", encoding="utf8") as out:
        out.write((ROOM / probe).read_text(encoding="utf8"))
    with (folder / "test27.cjs").open("x", encoding="utf8") as out:
        out.write(runner.replace("check-fabric26.js", probe).replace("motion26.json", "motion27.json"))
    target.write_text(overlay, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    build(parser.parse_args().stage.resolve(strict=True))
