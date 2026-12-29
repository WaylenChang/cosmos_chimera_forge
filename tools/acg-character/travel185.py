"""Measure continuous sleeve displacement alongside exact triangle contact."""
import mountedStudies as mounted_studies
from pathlib import Path
from cloth185 import room,base
from audit164 import audit
import os,sys,json,shutil,subprocess
from challenge182 import names

here=Path(__file__).parent

def run(folder,tag='travel',clips=names):
    # Track corresponding world-space vertices on both walls.
    wall=(here/'measure173.js').read_text().replace('const wallStats=new WeakMap();','const wallStats=new WeakMap(),previous185=new WeakMap();')
    wall=wall.replace('  wallStats.set(q,{count,', '''  const last=previous185.get(q);
  const travel={peak:0,index:0,rms:0};
  if(last){
   for(let i=0;i<2*N;i++){
    const shift=1000*pts[i].distanceTo(last[i]);
    travel.rms+=shift*shift;
    if(shift>travel.peak){travel.peak=shift;travel.index=i;}
    last[i].copy(pts[i]);
   }
   travel.rms=Math.sqrt(travel.rms/(2*N));
  }else previous185.set(q,pts.map(p=>p.clone()));
  wallStats.set(q,{travel,count,''')
    probe=(folder/'survey.js').read_text().replace('rows.length%6===0||t===c.duration?contacts(panels):null','contacts(panels)')
    probe=probe.replace(' const contacts=(()=>{',wall+'\n const contacts=(()=>{',1).replace('  return hits;', '  measureWalls(q,pts);return hits;',1).replace('rows.push({t,fitMs,hits,', 'rows.push({t,fitMs,hits,walls:panels.map(q=>wallStats.get(q)),',1)
    assert 'const hits=contacts(panels);' in probe and 'travel,count' in probe
    if folder.name in ('rain82cloth231','rain82cloth237','rain82cloth238','rain82cloth240','rain82cloth242') or folder.name in mounted_studies.folders:
        from survey229 import probe as with_assemblies
        assert probe==(folder.parent/'rain82cloth223/travel185.js').read_text()
        probe=with_assemblies()
    (folder/'travel185.js').write_text(probe)
    runner=(folder/'survey.cjs').read_text().replace("'survey.js'","'travel185.js'").replace('const count=await ev(\'asset.actualClips.size\');',"""const selection=await ev('[...asset.actualClips].map(([,c])=>c.name)');
 const ids="""+json.dumps(clips)+""".map(k=>selection.indexOf(k));
 if(ids.includes(-1))throw Error('Missing action');
 const count=ids.length;""").replace('for(let i=0;i<count;i+=step){','for(const i of ids){')
    assert 'for(const i of ids)' in runner
    (folder/'travel185.cjs').write_text(runner)
    subprocess.run(['node','travel185.cjs','detail'],cwd=folder,env={**os.environ,'CONTINUOUS':'1','OUT':tag},check=True)
    shutil.copyfile(folder/'studio.js',folder/tag/'studio.js')
    audit(folder/tag, expected_names=clips)
    discard_checkpoint(folder,tag)


def discard_checkpoint(folder,tag):
    # Keep interrupted runs resumable. The final report owns the completed rows.
    dest=folder/tag
    raw=dest/'clips.jsonl'
    if not raw.exists():return
    if dest.parent!=folder or raw.resolve()!=raw.absolute() or not (dest/'audit.json').is_file():
        raise ValueError(raw)
    rows=[item for line in raw.read_bytes().splitlines() for item in json.loads(line)]
    if not rows or rows!=json.loads((dest/'result.json').read_bytes()):
        raise ValueError('Checkpoint differs from final capture')
    raw.unlink()


if __name__=='__main__':
    run(room,'challenge')
    run(base)
    run(room,'faces',['chr_atk_sling_whirl','chr_run','chr_interact_pickup'])
