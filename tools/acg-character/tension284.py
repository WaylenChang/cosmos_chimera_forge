"""Continue coupled projection while internal rows carry excess tension."""
from cloth283 import room as base,change,shoulder,source,check,digest
from cloth199 import embed_kernel
from tempfile import TemporaryDirectory
from pathlib import Path
import json,shutil


def kernel(folder,extra):
    code=(base/'studio.js').read_text(encoding='utf8')
    k=(base/'weave.c').read_text()
    marker='static void solve182(void){'
    k=change(k,marker,"""static int tension284(void){
 for(int r=1;r<H-1;r++){
  double cut=0,l=0;
  for(int i=r*W+1;i<(r+1)*W;i++){
   cut+=length(sub(pattern179[side][i],pattern179[side][i-1]));
   l+=length(sub(data.p[i],data.p[i-1]));
  }
  if(l>1.04*cut)return 1;
 }
 return 0;
}
"""+marker)
    k=change(k,' for(int it=0;it<24;it++){\n  normals182();',f""" for(int it=0;it<{24+extra};it++){{
  if(it>=24&&(it-24)%4==0&&!tension284())break;
  normals182();""")
    return embed_kernel(base,folder,code,k,strip_debug=True)


def subset(root,src,tag,names):
    path=root/tag
    path.mkdir()
    shutil.copyfile(src/'studio.js',root/'studio.js')
    shutil.copyfile(src/'survey.js',root/'survey.js')
    shutil.copyfile(src/tag/'served.json',path/'served.json')
    data=json.loads((src/tag/'result.json').read_bytes())
    data['results']=[s for s in data['results'] if s['motion'] in names]
    assert len(data['results'])==len(names)
    (path/'result.json').write_text(json.dumps(data))


def probe(make,options,label):
    with TemporaryDirectory(dir=base) as tmp:
        root=Path(tmp)
        for src,tag,names in [(shoulder,'bend266',['chr_atk_bow_cone_19']),(source,'width262',['chr_run_0','chr_atk_bow_cone_11'])]:
            origin=root/tag
            origin.mkdir()
            subset(origin,src,tag,names)
            for option in options:
                d=origin/str(option)
                d.mkdir()
                (d/'studio.js').write_bytes(make(d,option).encode())
                check(d,origin,tag,len(names),diagnostic=True)
                raw=(d/'spread.json').read_bytes()
                for s in json.loads(raw)['samples']:
                    rows=s['timings205']
                    print(option,s['motion'],sum(s['after']),[round(x['now'],2) for x in rows],*[sum(x['after'][k] for x in rows) for k in ('thin','reversed','opposed')],flush=True)
                (base/f'{label}_{option}_{tag}.json').write_bytes(raw)


if __name__=='__main__':probe(kernel,[8,24,48],'tension284')
