from cloth182 import room,here
from replay161 import replay
import json


def perturb(folder):
    out=folder/'stability'
    out.mkdir(exist_ok=True)
    js=(folder/'studio.js').read_text(encoding='utf8')
    token="weave('coupled');"
    assert js.count(token)==1
    js=js.replace(token,"""{
    const before=draw154.map(face=>face.map(p=>p.clone()));
    weave('coupled');
    const solved=draw154.map(face=>face.map(p=>p.clone()));
    for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].copy(before[f][i]).addScalar(1e-13);
    weave('coupled');
    let diff=0;
    for(let f=0;f<2;f++)for(let i=0;i<N;i++){
      diff=Math.max(diff,draw154[f][i].distanceTo(solved[f][i]));
      draw154[f][i].copy(solved[f][i]);
    }
    sampleDeltas.push({motion:frame.sample.motion,side,mm:diff*1000});
    }""")
    (out/'studio.js').write_text(js,encoding='utf8')
    driver=out/'delta.cjs'
    driver.write_text((here/'surface166.cjs').read_text().replace(" console.log(sample.motion,original.join('/'),hits.join('/'));",""))
    metrics=out/'sensitivity.json'
    code=driver.read_text().replace('const totals=[];', 'const sampleDeltas=[],totals=[];').replace("console.log('peak mm',peak);","")
    driver.write_text(code+"\nfs.writeFileSync("+json.dumps(str(metrics))+",JSON.stringify(sampleDeltas));")
    replay(out,False,room/'surface/result.json',driver)


    rows=json.loads(metrics.read_text())
    assert len(rows)==20
    print(folder.name,'peak perturbation response mm',max(row['mm'] for row in rows))

if __name__=='__main__':
    perturb(room)
