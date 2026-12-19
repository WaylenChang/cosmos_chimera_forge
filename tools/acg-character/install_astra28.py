"""Add the Review28 overlay to an isolated, verified Review25 stage."""
import argparse
from pathlib import Path

from install_astra27 import ROOM, build, extend, require, studio


def overlay(s):
    p = (ROOM / "crown28.js").read_text(encoding="utf8")
    for marker in (" const disposeViews=clearViews;", "release26(v);clearGrip(v)",
                   "  if(saved.key===key)return;", "   if(meta?.singleSurface)update26(view,time,meta.rainProfile);"):
        require(s.count(marker) == 1, f"Missing viewer hook {marker}")
    s=s.replace(' const disposeViews=clearViews;',p+'\n const disposeViews=clearViews;').replace('release26(v);clearGrip(v)','dispose28(v);release26(v);clearGrip(v)')
    s=s.replace('  if(saved.key===key)return;',"""  if(role==='amemori_sumiha')lining28(mesh,g,saved.indices,partial&&lower);
  if(saved.key===key)return;""")
    s=s.replace('   if(meta?.singleSurface)update26(view,time,meta.rainProfile);',"""   if(meta?.singleSurface){
    update26(view,time,meta.rainProfile);
    (view.crown28??=crown28(view,meta.rainProfile)).update();
   }""").replace('臂章與軟布料 27','髮頂與內襯 28')
    s=s.replace("if(lower&&y>(roen?.63:yeh?(asset.outfit.get('bottoms')==='alternate'?.723:.758):.79)&&y<(roen?1.005:yeh?1.059:.998))continue;", "if(lower&&(roen?y>.63&&y<1.005:yeh?y>(asset.outfit.get('bottoms')==='alternate'?.723:.758)&&y<1.059:underSkirt28(y)))continue;")
    require(s.count("underSkirt28(y)") == 3, "Coverage predicate drift")
    return s


def capture_runner(runner):
    start = runner.index('if(process.argv[2]==="detail"){')
    end = runner.index('if(process.argv[2]==="body"){', start)
    capture = """if(process.argv[2]==="detail"){
 await ev(fs.readFileSync('capture-crown28.js','utf8'));
 const log=[];
 const tags=['front','quarter','side','back','top','high','hat'];
 if(r==='amemori_sumiha')tags.push('low','lowAlt','lowBack','lowRun');
 for(const tag of tags){
  const {jpg,...info}=await ev('shoot('+JSON.stringify(tag)+')');
  log.push(info);
  fs.writeFileSync(r+'-'+tag+'.jpg',Buffer.from(jpg.split(',')[1],'base64'),{flag:'wx'});
 }
 fs.writeFileSync(r+'-shots.json',JSON.stringify(log),{flag:'wx'});
 continue;
}
"""
    return runner[:start] + capture + runner[end:]


def stage(folder):
    target = folder / "studio.js"
    result = overlay(extend(studio(target.read_text(encoding="utf8"))))
    build(folder)
    runner = (folder / "test27.cjs").read_text(encoding="utf8")
    probe = "check-crown28.js"
    with (folder / probe).open("x", encoding="utf8") as out:
        out.write((ROOM / probe).read_text(encoding="utf8"))
    with (folder / "test28.cjs").open("x", encoding="utf8") as out:
        out.write(runner.replace("check-garments27.js", probe).replace("motion27.json", "motion28.json"))
    with (folder / "capture-crown28.js").open("x", encoding="utf8") as out:
        out.write((ROOM / "capture-crown28.js").read_text(encoding="utf8"))
    with (folder / "capture28.cjs").open("x", encoding="utf8") as out:
        out.write(capture_runner(runner))
    target.write_text(result, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    stage(parser.parse_args().stage.resolve(strict=True))
