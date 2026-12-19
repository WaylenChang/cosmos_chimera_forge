"""Build the Review26 studio overlay in a fresh Review25 stage."""
import argparse
from pathlib import Path

from check_astra25 import ROOT, ROLES, SNAPSHOT, load, require, sha

ROOM = ROOT / "tools/character-room"


def studio(source):
    patch = (ROOM / "fabric26.js").read_text(encoding="utf8")
    start = source.index("   const panels=view.studioSleeves")
    end = source.index("  };\n  character.addEventListener", start)
    source = source[:start] + "   if(meta?.singleSurface)update26(view,time,meta.rainProfile);\n" + source[end:]
    for old, new in (
        (" const disposeViews=clearViews;", patch + "\n const disposeViews=clearViews;"),
        ("for(const v of views)clearGrip(v)", "for(const v of views){release26(v);clearGrip(v)}"),
        ("服裝修正 25", "髮束與布料 26"),
    ):
        require(source.count(old) == 1, f"Missing studio hook {old}")
        source = source.replace(old, new)
    return source


def install(folder):
    receipt = load(folder / "stage.json")
    require(receipt["port"] not in (18353, 18354, 18355), "Use a new room")
    expected = load(SNAPSHOT)["files"]
    for name in ["studio.js", *(r + ".glb" for r in ROLES)]:
        require(sha(folder / name) == expected["review25/" + name], f"Unexpected {name}")
    runner = folder / "verify.cjs"
    require(sha(runner) == receipt["initial"][runner.name], "Runner drift")
    target = folder / "studio.js"
    overlay = studio(target.read_text(encoding="utf8"))
    text = runner.read_text(encoding="utf8")
    start = text.index('if(process.argv[2]==="detail"){')
    end = text.index('if(process.argv[2]==="body"){', start)
    probe = """if(process.argv[2]==="detail"){
 const data=await ev(fs.readFileSync('check-fabric26.js','utf8'));
 fs.writeFileSync(r+'-motion26.json',JSON.stringify(data));
 continue;
}
"""
    for name, data in [
        ("check-fabric26.js", (ROOM / "check-fabric26.js").read_text(encoding="utf8")),
        ("test26.cjs", text[:start] + probe + text[end:]),
        ("studio25.js", target.read_text(encoding="utf8")),
    ]:
        with (folder / name).open("x", encoding="utf8") as out:
            out.write(data)
    target.write_text(overlay, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    install(parser.parse_args().stage.resolve(strict=True))
