"""Sparse measurements with the complete mounted 30 Hz trajectory."""
import json,sys,os,subprocess,time
import survey315 as source
from probe214 import change
groups={'first':{'roll_dodge':[4],'getup':[13,19],'dodge_miss':[4,12]},
        'extra':{'defeated':[12,23],'field_deploy':[37,45],'pet_s':[40]}}
def schedule(names):
    if not names or len(names)!=len(set(names)):raise ValueError("Expected unique focus actions")
    known={k:v for g in groups.values() for k,v in g.items()}
    wanted={'chr_'+k:known[k] for k in names}
    records={}
    with (source.room/'survey315/clips.jsonl').open() as stream:
        for i,line in enumerate(stream):
            if any('"name":"'+k+'"' in line for k in wanted):
                c,=json.loads(line)
                records[c['name']]=[i,c['name'],sorted({t+d for t in wanted[c['name']] for d in (-1,0,1)}),len(c['rows'])]
    plan=[records[k] for k in wanted]
    for _,name,steps,total in plan:
        if min(steps)<0 or max(steps)>=total:raise ValueError(name)
    return plan
def run(room,port,out,names):
    plan=schedule(names)
    p=source.probe()
    p=change(p,'[first,last,dense]','[first,last,dense,name,steps,total]')
    p=change(p,'5*size','steps.length*size')
    p=change(p,'[0,1,2,3,4].filter(k=>Math.round(last*k/4)===i)','[steps.indexOf(i)].filter(k=>k>=0)')
    p=change(p,'for(const t of times){',"""if(c.name!==name||times.length!==total)throw Error('Schedule drift');
  for(const [step,t] of times.entries()){""")
    p=change(p,'   const panels=v.fabric26','   if(!steps.includes(step))continue;\n   const panels=v.fabric26')
    p=change(p,'sheet.sample(rows.length','sheet.sample(step')
    p=change(p,'rows.push({t,fitMs','rows.push({step,t,fitMs')
    p=change(p,'results.push({id,name:c.name','results.push({id,advanced:times.length,name:c.name')
    p=change(p,'canvas.height=3*size','canvas.height=5*size')
    p=change(p,'const focus=new V(0,.93,.06);', '''const focus=new V(0,.93,.06);
   if(row>=3){
    const mesh=v.meshes.find(({mesh:m})=>m.name==='Front_banner'&&m.visible).mesh;
    mesh.boneTransform(0,focus.fromBufferAttribute(mesh.geometry.attributes.position,0)).applyMatrix4(mesh.matrixWorld);
    focus.y-=.07;
   }''')
    p=p.replace('*3.85','*(row>=3?1.55:3.85)')
    p=change(p,'render(col,2,Math.PI*.79);','render(col,2,Math.PI*.79);render(col,3,0);render(col,4,-Math.PI/2);')
    s=source.control.runner().replace('19109/',str(port)+'/')
    s=change(s,'const room=__dirname;', 'const room='+json.dumps(str(room))+';')
    s=change(s,'await send("Page.addScript','await send("Page.enable");await send("Page.addScript')
    s=s[:s.index(' const probe=')]+""" const probe="""+json.dumps(p)+""";
 const plan="""+json.dumps(plan)+""",count=plan.length,rows=[];
 for(const [i,name,steps,total] of plan){
  const result=await ev('('+probe+')('+JSON.stringify([i,i+1,true,name,steps,total])+')');
  if(result[0].rows.length!==steps.length)throw Error('Missing steps');
"""+s[s.index('  if(result.length'):]
    s=change(s,'console.log(progress);','console.log(progress,Date.now());')
    import re
    if not re.fullmatch('[a-zA-Z0-9_-]+',out):raise ValueError(out)
    target=room.parent/('focus'+room.name[-3:]+'_'+out)
    s=change(s,'fs.mkdirSync(process.env.OUT);','process.env.OUT='+json.dumps(str(target))+';fs.mkdirSync(process.env.OUT);')
    start=time.monotonic()
    subprocess.run(['node','-','detail'],input=s.encode(),check=True,env=dict(os.environ,ROOM_CDP_PORT='19383',OUT=out,BASE155='0',DENSE=''))
    elapsed=time.monotonic()-start
    (target/'timing.json').write_text(json.dumps(dict(seconds=elapsed,plan=plan)))
    print(elapsed)
if __name__=='__main__':
    version,out,*args=sys.argv[1:]
    args=[a.removeprefix('chr_') for a in args]
    names=list(groups[args[0]]) if len(args)==1 and args[0] in groups else args
    if not names:raise ValueError('Specify a focus group or actions')
    if version=='315':
        source.verify()
        room=source.room
    elif version=='316':
        import survey316
        survey316.verify()
        room=survey316.room
    else:raise ValueError(version)
    run(room,18800+int(version),out,names)
