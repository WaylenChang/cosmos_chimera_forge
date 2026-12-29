"""Relax a compressed shoulder after reconstructing both lining walls."""
from cloth286 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth287'


def material(code):
    code=change(code,' function spread238(){',' function spread238(finished=false){')
    code=change(code,'depth,16,.35/Math.sqrt(depth),inward171,thickness172))break;', 'depth,16,.35/Math.sqrt(depth),inward171,thickness172,finished))break;')
    return change(code,'spread239();finish254();trace163("final")','spread239();finish254();spread238(true);trace163("final")')


def stage():
    assert digest(base/'studio.js')=='ef0c7934434f8a8fa1af9bf217cf48d348c48f9c9f53f605072695a568d6aa76'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19086,19087)

if __name__=='__main__':stage()
