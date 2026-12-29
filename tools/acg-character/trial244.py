"""Bound the global area change while updating only the rows affected by a seam rotation."""
from trial243 import material as previous,change,here,check,base,TemporaryDirectory,Path,subprocess,shutil


def material(code):
    code=previous(code)
    code=change(code,' function buckle243(){',(here/'area244.js').read_text()+""" function buckle243(){
  let errors=null;""")
    code=change(code,'   if(length>=.985*total)continue;',"""   if(length>=.985*total)continue;
   if(!errors)errors=draw154.map((p,f)=>area244(p)-cut244[f]);""")
    code=change(code,'    const next=strain201(0);\n    if(next.energy<before.energy&&bounded215(next,before,1e-10)&&',"""    const next=strain201(0);
    const start=lower?40-depth:0,end=start+depth;
    const trial=errors.map((e,f)=>e+area244(draw154[f],start,end)-area244(saved206[f],start,end));
    if(trial.every((e,f)=>Math.abs(e)<=Math.abs(errors[f])+1e-10)&&
       next.energy<before.energy&&bounded215(next,before,1e-10)&&""")
    return change(code,'     before=next;\n    }else{\n     copy185(draw154,saved206);copy185(dirs172,lining206);','     before=next;errors=trial;\n    }else{\n     copy185(draw154,saved206);copy185(dirs172,lining206);')


if __name__=='__main__':
    from cloth238 import room as control
    code=material((base/'studio.js').read_text(encoding='utf8'))
    subprocess.run(['node','--check'],input=code.encode(),check=True)
    with TemporaryDirectory(dir=base) as tmp:
        d=Path(tmp)
        (d/'studio.js').write_bytes(code.encode())
        check(d,control)
        shutil.copyfile(d/'spread.json',base/'trial244.json')
