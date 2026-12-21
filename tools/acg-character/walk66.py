"""Build the 65f control probe or a derivative with the same pose ledger."""
import json,shutil,sys,subprocess
from pathlib import Path
from hashlib import sha256
from motion64 import BASE,edit

source=BASE/'hang61walk65f'
tools=Path(__file__).parent
def build(tag,port):
    assert tag in ('66base','66a','66b','66c')
    root=BASE/('hang61walk'+tag)
    read=lambda p:p.read_text(encoding='utf8')
    for role in ['roen','yeh_chengxi','amemori_sumiha']:
        for name,digest in json.loads((source/role/'served.json').read_bytes()).items():
            assert sha256((source/name.replace('-astra_fit','')).read_bytes()).hexdigest()==digest
    studio=read(source/'studio.js')
    if tag!='66base':
        studio=edit(studio,read(tools/'walk65.js').strip(),read(tools/'thigh66.js')+read(tools/'walk66.js').strip())
        if tag=='66c':
            studio=edit(studio,'underBand?.022*THREE.MathUtils.smoothstep(station,.875,.969)','underBand?.027*THREE.MathUtils.smoothstep(station,.782,.895)')
        studio=studio.replace('步行候選 · 65f','步行候選 · '+tag).replace('步行候選 65f','步行候選 '+tag)
    audit=read(tools/'pocket66.js')+'\n'+read(source/'audit.js')
    audit=edit(audit,'const peaks={},fit=[]','const pocket=[],peaks={},fit=[]')
    audit=edit(audit,'pose(i*D/steps);',"""pose(i*D/steps);
    if(role==='amemori_sumiha')pocket.push({i,mode,boxes:pocket66(v)});""")
    audit=edit(audit,'return {peaks,fit','return {pocket,peaks,fit')
    audit=edit(audit,'Hip pocket|Clasp','Utility strap|Clip|Pocket bridge|Hip pocket|Clasp')
    audit=edit(audit,"face:['Hips'", "leg:['RightUpperLeg',[-.11,.714,0],[-.19,.04,.39]],face:['Hips'")
    audit=edit(audit,"'hip','front'","'hip','front','leg'")
    audit=edit(audit,'faces.push({tri,box:', 'faces.push({tri,j,box:')
    audit=edit(audit,'all.push({id,box,target,faces()', 'all.push({id,box,target,p,ix,faces()')
    audit=edit(audit,'let count=0;', 'let count=0;const zone=new T.Box3();')
    audit=edit(audit,'(cut(f.tri,h.tri)||cut(h.tri,f.tri)))count++;',"""(cut(f.tri,h.tri)||cut(h.tri,f.tri))){
      count++;
      for(let k=f.j;k<f.j+3;k++)zone.expandByPoint(new V().fromBufferAttribute(a.p,a.ix?a.ix.getX(k):k));
    }""")
    audit=edit(audit,"if(count)hits[a.id+'|'+b.id]=count;", """if(count){
   hits[a.id+'|'+b.id]=count;
   info[a.id+'|'+b.id]=[...zone.min.toArray(),...zone.max.toArray()].map(x=>Math.round(x*1000));
  }""")
    audit=edit(audit,'info:i===0?info:undefined','info')
    root.mkdir()
    for name,data in [('studio.js',studio),('audit.js',audit),('stage.json',json.dumps({'port':port})),
                      *[(n,read(source/n).replace(':18590/',f':{port}/')) for n in ('audit.cjs','verify.cjs')]]:
        (root/name).write_text(data,encoding='utf8')
        if name!='stage.json':subprocess.run(['node','--check',root/name],check=True)
    for p in [*source.glob('*.bin'),*source.glob('*.glb'),source/'original.json']:
        shutil.copyfile(p,root/p.name)

if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]))
