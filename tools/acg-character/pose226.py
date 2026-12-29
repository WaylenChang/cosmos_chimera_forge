"""Use the same skinned arm for every contact candidate of a single integration call."""
from wall225 import compile_player,room,base,digest,here,change,build_replay,TemporaryDirectory,Path,subprocess,json
from profile205 import instrument


def update(code):
    code=change(code,''' return (p,probe=false)=>{
  for(const [i,v] of points)read(i,v);
  refit(root);''',''' // The tree is invalid at every new pose, including zero-time edits.
 let prepared226=false;
 function contact226(p,probe=false){
  if(!prepared226){
   for(const [i,v] of points)read(i,v);
   refit(root);
   prepared226=true;
  }''')
    code=change(code,'''  return hits;
 };
}

function sleevePaths''','''  return hits;
 }
 contact226.invalidate=()=>{prepared226=false};
 return contact226;
}

function sleevePaths''')
    code=change(code,' function support172(){',' let binned226=false;\n function support172(){')
    code=change(code,'  for(const bin of bins172)bin.length=0;', '  if(!binned226){\n   for(const bin of bins172)bin.length=0;')
    code=change(code,'   bins172[Math.floor(32*t)].push(v);\n  }','   bins172[Math.floor(32*t)].push(v);\n   }\n   binned226=true;\n  }')
    code=change(code,'  seed215=valid215&&!reset&&dt>0;', '''  contact196.invalidate();binned226=false;
  seed215=valid215&&!reset&&dt>0;''')
    # Reject non-overlap with the root before entering any tree calls.
    return change(code,'   box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);','''   const lo=root.box.min,hi=root.box.max;
   if((a.x<lo.x&&b.x<lo.x&&c.x<lo.x)||(a.x>hi.x&&b.x>hi.x&&c.x>hi.x)||
      (a.y<lo.y&&b.y<lo.y&&c.y<lo.y)||(a.y>hi.y&&b.y>hi.y&&c.y>hi.y)||
      (a.z<lo.z&&b.z<lo.z&&c.z<lo.z)||(a.z>hi.z&&b.z>hi.z&&c.z>hi.z))continue;
   box.min.set(Math.min(a.x,b.x,c.x),Math.min(a.y,b.y,c.y),Math.min(a.z,b.z,c.z));
   box.max.set(Math.max(a.x,b.x,c.x),Math.max(a.y,b.y,c.y),Math.max(a.z,b.z,c.z));''')


def stage(tmp):
    code=update(compile_player(tmp))
    (tmp/'studio.js').write_bytes(code.encode())
    return code


def measure(tmp,source):
    program=instrument(build_replay(tmp,'surface166.cjs'))
    result=subprocess.run(['node',here/'browserReplay200.cjs',source/'bowShots/result.json'],input=program.encode(),stdout=subprocess.PIPE,check=True,timeout=420)
    data=json.loads(result.stdout)
    assert data['peakMM']==0 and len(data['samples'])==13
    for key in ('support172','resolve196','weave:coupled'):
        print(key,sum(s['timings205'][key]['ms'] for s in data['samples']))
    return data


if __name__=='__main__':
    import sys
    source=room if sys.argv[1:]==['223'] else base
    with TemporaryDirectory(dir=room) as path:
        tmp=Path(path)
        stage(tmp)
        report=measure(tmp,source)
        (room/('pose226-'+source.name[-3:]+'.json')).write_text(json.dumps(report,indent=2))
