"""Separate the compliant support from cut-limited pleats and trim."""
import json,sys,shutil,math
from pathlib import Path
import survey309 as control
from cloth309 import room as base,digest,publish,wasm97
from probe214 import change
from html import escape

here=Path(__file__).resolve().parent
room=base.parent/'rain82cloth313'

def candidate():
    if digest(base/'studio.js')!=control.player:raise ValueError('309 drift')
    s=(base/'studio.js').read_text(encoding='utf8')
    def patch(a,b):
        nonlocal s
        s=change(s,a,b)
    marker='function skirtMaterial(targets,depth,columns,closed){'
    patch(marker,(here/'cut313.js').read_text(encoding='utf8')+'\n'+marker+"""
 const material=cut313(targets[0].m.userData.studyPart,columns===3);""")
    patch('link(q,r,c-1,.76)','link(q,r,c-1,material.side)')
    patch('surfaces.push({...item,n,move','surfaces.push({...item,fabric:tube?null:cut313(part,ribbon),n,move')
    patch('len[z]=c?s.restWidth[i]:closed?', '''const rest=s.restWidth[i];
    const allowed=rest*(1+s.fabric.give);
    len[z]=c?Math.min(allowed,Math.max(rest,pos[z].distanceTo(pos[z-1]))):closed?''')
    patch('const error=len-s.restWidth[first+Math.max(c,j)];', '''const rest=s.restWidth[first+Math.max(c,j)];
       const error=len-Math.min(rest*(1+s.fabric.give),Math.max(rest,len));''')
    patch('link(i,s,i-1,1);','''link(i,s,i-1,s.fabric.give?.4:1);
      if(i%w>=2&&s.fabric.fold)link(i,s,i-2,s.fabric.fold);''')
    patch('force.addScaledVector(d,4);','force.addScaledVector(d,s.fabric.give?4:1.5);')
    patch('   cloth290(active,48);','   cloth290(active,48);\n   for(const s of active)balance313(s);')
    patch('    tighten307(surface);','    tighten307(surface);\n    limit313(surface,true);')
    patch('  item.follow=[];', '  item.piping=piping313(item);\n  item.follow=[];')
    patch('for(const {t,p,refs,follow} of trim){','for(const {t,p,refs,follow,piping} of trim){')
    patch('    const ref=refs[i];\n    offset.fromBufferAttribute(p,i)', '''    piping.points[i].copy(pt);
   }
   piping.fit();
   for(let i=0;i<p.count;i++){
    pt.copy(piping.points[i]);
    const ref=refs[i];
    offset.fromBufferAttribute(p,i)''')
    return s

def inputs():
    expected=control.inputs()
    expected['served.json']['studio.js']=digest(room/'studio.js')
    return expected

def probe():
    s=control.probe()
    s=change(s,'function waist294(bottoms,pieces)','function waist294(bottoms,pieces,extension)')
    s=change(s,'   if(!w)continue;\n   const key=ribbon?',"""   if(!w){
    if(/^Waist_sling/.test(m.name))continue;
    const cut=m.geometry.userData.cut156,idx=m.geometry.index.array;
    const x=Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
    const a=new V(),b=new V();
    let peak=0;
    for(let j=0;j<idx.length;j++){
     const k=idx[j],l=idx[j%3===2?j-2:j+1];
     peak=Math.max(peak,x[k].distanceTo(x[l])-a.fromBufferAttribute(cut,k).distanceTo(b.fromBufferAttribute(cut,l)));
    }
    extension.trim=Math.max(extension.trim,1000*peak);
    continue;
   }
   const key=ribbon?""")
    s=change(s,'     rec[f+2]=Math.max(rec[f+2],Math.abs(error)*1000);',"""     rec[f+2]=Math.max(rec[f+2],Math.abs(error)*1000);
     const kind=ribbon?'ribbon':key;
     extension[kind]=Math.max(extension[kind]||0,1000*error);""")
    s=change(s,'const pieces={},waist=waist294(bottoms,pieces);','const pieces={},extension={trim:0},waist=waist294(bottoms,pieces,extension);')
    s=change(s,'hits,pieces,thighs,','hits,pieces,thighs,extension,')
    return s

def verify(stage=False):
    code=candidate()
    if stage:
        room.mkdir(exist_ok=False)
        for f in ('weave.c','weave.wasm'):shutil.copyfile(base/f,room/f)
        publish(base,room,code,19109,19113)
    if (room/'studio.js').read_bytes()!=code.encode():raise ValueError('Player mismatch')
    for f,src in [('coverage.js',probe()),('coverage.cjs',control.runner().replace('19109/','19113/'))]:
        if stage:(room/f).write_bytes(src.encode())
        if (room/f).read_text(encoding='utf8')!=src:raise ValueError(f)

class PieceProgress(control.PieceProgress):
    def __init__(self):
        super().__init__()
        self.widths=[]
    def record(self,clip):
        super().record(clip)
        keys=('Red skirt','Over skirt','Apron','ribbon','trim')
        peaks=[max(r['extension'][k] for r in clip['rows']) for k in keys]
        if not all(math.isfinite(v) for v in peaks):raise ValueError('Nonfinite width')
        self.widths.append((clip['name'],peaks))
    def update(self,job):
        details=super().update(job)
        rows=''.join('<tr><td>'+escape(name)+'</td>'+''.join(f'<td>{v:.5f}</td>' for v in peaks)+'</tr>' for name,peaks in reversed(self.widths))
        return '<h2>最大橫向拉長量（毫米）</h2><p>雙面逐列量測，飾邊按三角形邊長。下表另列壓縮與拉長的絕對誤差。</p><div style="max-height:40vh;overflow:auto"><table><tr><th>動作</th><th>底裙</th><th>外褶</th><th>前掛</th><th>垂飾</th><th>飾邊</th></tr>'+rows+'</table></div>'+details

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        probe()
        verify(True)
