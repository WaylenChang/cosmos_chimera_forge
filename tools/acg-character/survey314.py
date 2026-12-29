"""Separate attached hardware from sewn trim on the 309 pattern."""
import survey313 as prior
from survey313 import here,base,control,digest,publish,change,wasm97,sys,shutil
room=base.parent/'rain82cloth314'

def candidate():
    s=prior.candidate()
    def edit(a,b):
        nonlocal s
        s=change(s,a,b)
    marker='function skirtFinish(targets){'
    edit(marker,(here/'hardware314.js').read_text(encoding='utf8')+'\n'+marker+'\n const hardware=[];')
    edit("if(!['Red skirt','Over skirt','Apron'].includes(part)&&!tube&&!ribbon)continue;",
         "const attached=!['Red skirt','Over skirt','Apron'].includes(part)&&!tube&&!ribbon;")
    edit('if(!width){trim.push(item);continue}', 'if(attached){hardware.push(item);continue}\n  if(!width){trim.push(item);continue}')
    edit(' const finishTrim=stitchTrim(surfaces,trim);',' const finishTrim=stitchTrim(surfaces,trim),finishHardware=fittings314(hardware);')
    edit('  finishTrim();','  finishTrim();finishHardware();')
    edit('  item.piping=piping313(item);',"""  item.piping=piping313(item);
  if(/^Embroidered_crest/.test(item.t.m.name)){
   const {points}=item.piping;
   const fit=mount314([item]);
   item.piping.fit=()=>{
    const result=fit(points)[0];
    points.forEach((v,i)=>v.copy(result[i]));
   };
  }""")
    edit('for(let k=0;k<18;k++)for(let j=0;j<edges.length;j++){', '''for(let k=0;k<120;k++){
   let peak=0;
   for(let j=0;j<edges.length;j++){''')
    edit('d.multiplyScalar(.5*(1-l/size));a.add(d);b.sub(d);','''peak=Math.max(peak,size-l);
   d.multiplyScalar(.84*(1-l/size));a.add(d);b.sub(d);
   }
   if(peak<1e-7)break;''')
    return s

def probe():
    s=change(prior.probe(),'    extension.trim=Math.max(extension.trim,1000*peak);',"""    const category=/^(Game_strap|Utility_strap)/.test(m.name)?'strap':
      ['Red skirt','Over skirt','Apron'].includes(m.userData.studyPart)?'trim':'hardware';
    extension[category]=Math.max(extension[category]||0,1000*peak);
    extension[m.name]=1000*peak;""")
    return s

def inputs():
    d=control.inputs()
    d['served.json']['studio.js']=digest(room/'studio.js')
    return d

def verify(stage=False,room=room,code=None,port=19114):
    if code is None:code=candidate()
    if stage:
        room.mkdir(exist_ok=False)
        for f in ('weave.c','weave.wasm'):shutil.copyfile(base/f,room/f)
        publish(base,room,code,19109,port)
    if (room/'studio.js').read_bytes()!=code.encode():raise ValueError('Player mismatch')
    for f,src in [('coverage.js',probe()),('coverage.cjs',control.runner().replace('19109/',f'{port}/'))]:
        if stage:(room/f).write_bytes(src.encode())
        if (room/f).read_text(encoding='utf8')!=src:raise ValueError(f)

class PieceProgress(prior.PieceProgress):
    def record(self,clip):
        super().record(clip)
        self.widths[-1][1].extend(max(r['extension'][k] for r in clip['rows']) for k in ('hardware','strap'))
    def update(self,job):
        return super().update(job).replace('<th>飾邊</th>','<th>飾邊</th><th>硬件</th><th>繫帶</th>')

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:verify(True)
