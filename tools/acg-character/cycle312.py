"""Paired mounted comparison of all large cycle translations and one in-place control."""
from cloth312 import base,room,candidate,change,digest
from wrap309 import roster,inputs,json,math,escape
from survey309 import PieceProgress
from pathlib import Path
import sys

def select():
    d=json.loads((base/'wrap309/rig.json').read_bytes())['data']
    assert [(x['name'],x['duration']) for x in d]==[(n,t) for n,t,_ in roster()]
    moves=[i for i,c in enumerate(d) if math.hypot(*c.get('cycle',[]))>350]
    assert len(moves)==16
    moves.sort(key=lambda i:d[i]['duration'])
    moves.insert(2,next(i for i,c in enumerate(d) if c['name']=='chr_run'))
    return moves,[d[i] for i in moves]

def stage(write=False):
    assert candidate().encode()==(room/'studio.js').read_bytes()
    order,clips=select()
    js=(base/'wrap309.js').read_text()
    js=change(js,'[120, 137, 103, 129, 4].map(i=>clips[i])',json.dumps(order)+'.map(i=>clips[i])')
    js=change(js,' const wallStats=', ' let offset312=null;\n const wallStats=')
    js=change(js,'   const hits=contacts(panels);','''   offset312=null;
   if(rows.length===edge){
    const path=c.tracks.find(t=>t.name===v.root.name+'.position');
    if(path){
     const x=path.values;
     offset312=new V().fromArray(x,0).sub(new V().fromArray(x,x.length-3))
       .applyMatrix3(new THREE.Matrix3().setFromMatrix4(v.root.parent.matrixWorld));
     if(offset312.length()<=.35)offset312=null;
    }
   }
   const hits=contacts(panels);''')
    js=change(js,'    const shift=1000*pts[i].distanceTo(last[i]);','    if(offset312)last[i].add(offset312);\n    const shift=1000*pts[i].distanceTo(last[i]);')
    js=change(js,'const focus=new V(0,.93,.06);','const focus=v.root.getWorldPosition(new V());focus.y=.93;focus.z+=.06;')
    js=change(js,'rows.push({t,phase:', 'rows.push({t,shift:v.cloth86.shift312?.toArray()??null,phase:')
    r=(base/'wrap309.cjs').read_text()
    r=change(r,"const base=control?'http://127.0.0.1:18956/' :'http://127.0.0.1:19109/';",'')
    r=change(r,' const served={};',""" const close=[];
 async function open(version){
 const base='http://127.0.0.1:'+(version===309?19109:19112)+'/';
 const served={};""")
    r=change(r,"control?'../rain82drape155':'.'","'../rain82cloth'+version")
    r=r.replace("OUT+'/served.json'","OUT+'/'+version+'-served.json'").replace("OUT+'/mount.json'","OUT+'/'+version+'-mount.json'")
    r=change(r,' try{\n await send("Page.addScript',' close.push(async()=>{ws.close();await fetch(api+"close/"+tab.id)});\n await send("Page.addScript')
    r=r[:r.index(' const probe=')]+''' return ev;
 }
 }
 try{
  const probe=fs.readFileSync('cycle312.js','utf8'),rows=[];
  const ports=[await open(309),await open(312)];
  for(let i=0;i<COUNT;i++){
   for(let k=0;k<2;k++){
    const result=await ports[k]('('+probe+')(['+i+','+(i+1)+',true])');
    if(result.length!==1)throw Error('Incomplete clip');
    const clip=result[0],image=Buffer.from(clip.sheet,'base64');
    if(image.length<2000||image[0]!==255||image[1]!==216)throw Error('Missing dressed sheet');
    fs.writeFileSync(path.join(process.env.OUT,rows.length+'.jpg'),image,{flag:'wx'});
    delete clip.sheet;
    rows.push(clip);
    const progress=rows.length+'/'+(2*COUNT)+' '+(k?312:309)+' '+clip.name;
    console.log(progress);
    fs.appendFileSync(process.env.OUT+'/clips.jsonl',JSON.stringify(result)+'\\n');
    fs.appendFileSync(process.env.OUT+'/progress.log',new Date().toISOString()+' '+progress+'\\n');
   }
  }
  fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(rows));
 }finally{await Promise.all(close.map(f=>f()))}
})().catch(e=>{console.error(e);process.exitCode=1})
'''.replace('COUNT',str(len(order)))
    for f,body in [('cycle312.cjs',r),('cycle312.js',js)]:
        if write:(room/f).write_bytes(body.encode())
        assert (room/f).read_text()==body

if __name__=='__main__':stage(True)

class PairProgress:
    def __init__(self):
        self.clips=select()[1]
        self.offset=0
        self.history=[]
        self.results=[]
        self.checks=[PieceProgress(),PieceProgress()]

    def record(self,c):
        i,k=divmod(len(self.history),2)
        meta=self.clips[i]
        edge=meta['edge']
        assert (meta['name'],meta['duration'])==(c['name'],c['duration'])
        assert len(c['rows'])==edge+3
        self.checks[k].record(c)
        for j,r in enumerate(c['rows']):
            assert r['t']==j/30 and abs(r['phase']-j/30%c['duration'])<1e-10
            if k and j==edge and math.hypot(*meta.get('cycle',[]))>350:
                assert math.dist([x*1000 for x in r['shift']],meta['cycle'])<1e-4
            else:assert r['shift'] is None
        self.history.append(c)
        if not k:return
        a,b=self.history[-2:]
        new=[]
        for j,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            if j<edge or not b['rows'][edge]['shift']:
                assert {key:v for key,v in x.items() if key!='fitMs'}=={key:v for key,v in y.items() if key!='fitMs'},(c['name'],j,'non-wrap drift')
            for q,s in enumerate(y['walls']):
                for key in ('thin','reversed','opposed'):
                    old=x['walls'][q][key]
                    if s[key]>old:new.append([j,q,key,old,s[key]])
            for name,p in y['pieces'].items():
                for col in range(7):
                    old=x['pieces'][name][col]
                    if p[col]>old+1e-5:new.append([j,name,col,old,p[col]])
            for key in ('thighs','hits'):
                if x[key]!=y[key]:new.append([j,key,x[key],y[key]])
        def vals(c):
            frames=c['rows'][edge:]
            return dict(peak=max(w['travel']['peak'] for w in frames[0]['walls']),
              length=max(p[1] for r in frames for p in r['panels']),
              gauge=max(p[4] for r in frames for p in r['panels']),
              width=max(max(abs(s[0]),s[1]) for r in frames for s in r['strain']),
              arm=sum(len(h) for r in frames for h in r['hits']),
              leg=sum(len(h) for r in frames for _,h in r['thighs']),
              reverse=sum(w['reversed'] for r in frames for w in r['walls']),
              opposed=sum(w['opposed'] for r in frames for w in r['walls']))
        self.results.append(dict(name=c['name'],before=vals(a),after=vals(b),new=new))

    def update(self,job):
        path=job/'clips.jsonl'
        if path.exists():
            with path.open('rb') as f:
                f.seek(self.offset)
                for line in f:
                    if not line.endswith(b'\n'):break
                    c,=json.loads(line)
                    self.record(c)
                    self.offset+=len(line)
            target=job/'comparison.json'
            if self.results and len(self.results)!=getattr(self,'saved',0):
                target.write_text(json.dumps(self.results,allow_nan=False))
                self.saved=len(self.results)
        out=[f'<h2>跨循環成對量測　{len(self.results)} / {len(self.clips)}</h2><p>309 → 312。袖布位移已扣除根骨回移，仍包含手臂動作。其餘數值涵蓋回繞當下與後兩步。數值單位為毫米，穿插按三角面計。點版本看穿著畫面。</p>',
             '<div style="overflow:auto"><table><tr><th>動作</th><th>畫面</th><th>袖布位移</th><th>縱向誤差</th><th>厚度誤差</th><th>橫向誤差</th><th>穿臂</th><th>穿腿</th><th>袖布翻面</th><th>袖布對折</th></tr>']
        for i,r in enumerate(self.results):
            cells=''.join(f"<td>{a:.5g} → {r['after'][k]:.5g}</td>" for k,a in r['before'].items())
            out.append(f"""<tr><td>{escape(r['name'])}</td><td><a href="{i*2}.jpg">309</a> · <a href="{i*2+1}.jpg">312</a></td>{cells}</tr>""")
        return ''.join(out)+'</table></div>'

def finish(job,data):
    from progress212 import verify_archive
    for version in ('309','312'):
        expected=inputs()
        if version=='312':expected['served.json']['studio.js']=digest(room/'studio.js')
        for key,val in expected.items():assert json.loads((job/(version+'-'+key)).read_bytes())==val
    p=PairProgress()
    p.update(job)
    assert len(p.results)==len(p.clips) and len(data)==2*len(p.clips)
    verify_archive(job,data)
    (job/'complete.json').write_text(json.dumps(dict(pairs=len(p.results),frames=sum(len(x['rows']) for x in data))))
