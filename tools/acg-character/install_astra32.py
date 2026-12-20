"""Install Review32 in an independent sibling of the pinned local Review31."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

dest = Path(sys.argv[1]).resolve()
if dest.name != 'review32':
    raise ValueError(dest)
src = dest.parent / 'review31'
room = Path(__file__).resolve().parents[1] / 'character-room'
dest.mkdir(exist_ok=True)
for name, digest in json.loads((src/'served.json').read_bytes()).items():
    path = src / name.replace('-astra_fit','')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    if path.suffix=='.glb':
        if not (dest/path.name).exists():
            shutil.copyfile(path,dest/path.name)
        elif (dest/path.name).read_bytes()!=path.read_bytes():
            raise ValueError(path.name)
s=(src/'studio.js').read_text(encoding='utf8')
def patch(a,b):
    global s
    if s.count(a)!=1:
        raise ValueError(a)
    s=s.replace(a,b)
patch('function tailor27(', (room/'fit32.js').read_text(encoding='utf8')+'\nfunction tailor27(')
patch(' openings31(meshes,role,cleanup);',''' fit32(meshes,role,cleanup,find,hide,attach,plain,grid,updates);
 openings31(meshes,role,cleanup);''')
patch('x<(roen?.225:yeh?.206:.29)','x<(roen?.225:yeh?.265:.29)')
patch('const ribs=[.245,.32,.395]', '''let fall32=0;
  const ribs=[.245,.32,.395]''')
patch('const fold=Math.sin(65*', '''// Fan the hanging panel around the outside of the forearm.
      const spread=fall32*smooth26(0,.153,d);
      const across=smooth26(.242,.4,Math.abs(x));
      const fan=new V(side*(across-.42)*.094*spread,0,(across-.5)*.054*spread);
      v.add(fan.applyMatrix3(new T.Matrix3().setFromMatrix4(inv)));
      const fold=Math.sin(65*''')
patch('const arm=upper();', '''const arm=upper();
   // With the arm down, the hanging silk has to fall outside the hip.
   const fall=fall32=smooth26(.24,.91,-new V(side,0,0).transformDirection(s.frame).y);''')
patch('delta[k].applyMatrix3(new T.Matrix3().setFromMatrix4(inv));','''const ease=smooth26(0,.125,d);
     delta[k].x+=side*fall*ease*.119;
     delta[k].z-=fall*ease*.055;
     delta[k].applyMatrix3(new T.Matrix3().setFromMatrix4(inv));''')
# Bring the existing shoulder pad and its keeper over the new collar.
patch('y-.016*smooth26(1.315,1.4,y),z-front*(.034+.025*top)', '''y+.016*smooth26(1.315,1.4,y),
     z-front*(.034+.025*top)+.018*front*smooth26(1.286,1.354,y)''')
patch('束帶與衣口 31','肩帶與衣領 32')
(dest/'studio.js').write_text(s,encoding='utf8')
(dest/'stage.json').write_text('{"port":18362}',encoding='utf8')
shutil.copyfile(room/'check32.cjs',dest/'verify.cjs')
shutil.copyfile(room/'probe32.js',dest/'probe32.js')




