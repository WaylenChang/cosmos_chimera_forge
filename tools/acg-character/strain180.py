from cloth179 import room
from replay161 import replay
import json
def trace(source=room,control=room):
    out=source/'strain180'
    out.mkdir(exist_ok=True)
    data=json.loads((control/'surface/result.json').read_text())
    data['results']=[x for x in data['results'] if x['motion']=='chr_run_21']
    assert len(data['results'])==1
    (out/'frame.json').write_text(json.dumps(data))
    code=(source/'studio.js').read_text(encoding='utf8')
    i=code.index('trace163("surface");')
    j=code.index('trace163("final");',i)
    body=code[i:j]
    for token in ['weave();','paths();','turn163(draw154,.20);','weave(true,k===0);','slit166();','compression170();',"weave('area');",'paths(true);',"weave('transfer');",'support172();']:
        body=body.replace(token,token+'probe('+json.dumps(token)+');')
    code=code[:i]+"""function probe(name){
 if(side!=='Right')return;
 const p=draw154[0],d=(r,c,k)=>Math.round(10000*p[r*57+c].distanceTo(p[r*57+c+k]))/10;
 const row={name,y:d(10,20,57),x:d(2,41,1),near:Array.from({length:8},(_,k)=>d(7+k,20,57))};
 frame.sample.probes??=[];frame.sample.probes.push(row);
 }
 probe('start');"""+body.replace('if(k%3===2)paths()', 'if(k%3===2){paths();probe("path")}').replace('paths(true)}','paths(true);probe("restore")}')+code[j:]
    (out/'studio.js').write_text(code,encoding='utf8')
    driver=(__import__('pathlib').Path(__file__).parent/'surface166.cjs').read_text().replace('totals.push([sample.motion,original,hits]);','totals.push([sample.motion,original,hits]);globalThis.probes=sample.probes;')
    driver+="\nfs.writeFileSync("+json.dumps(str(out/'trace.json'))+",JSON.stringify(globalThis.probes));"
    (out/'trace.cjs').write_text(driver)
    replay(out,True,out/'frame.json',out/'trace.cjs')
    for i,r in enumerate(json.loads((out/'trace.json').read_text())):
        if i<7 or i>=45 or 'path' in r['name']:print(i,*r.values())
if __name__=='__main__':trace()
