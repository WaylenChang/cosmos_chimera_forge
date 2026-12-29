"""One-pass dressed survey with per-piece invariants, thigh checks and matched views."""
from cloth309 import room,base,receipt,digest
from probe214 import change
from survey294 import WaistProgress,readings
from survey307 import inputs as control
from pathlib import Path
from html import escape
import json,math
here=Path(__file__).parent
player='3b7607663a7e0f6645aff934d73b5fd7edfb83adcca379ef9e138c8436183a2c'

def inputs():
    expected=control()
    expected['served.json']['studio.js']=player
    return expected

def probe():
    src=(base/'coverage.js').read_text()
    arm=src[src.index(' const contacts='):src.index(' const stations=')]
    leg=change(arm,' const contacts=',' const thighs309=')
    leg=change(leg,'/UpperArm|LowerArm|ForeArm/','/UpperLeg/').replace('No arm skin','No thigh skin')
    leg=change(leg,'[q.geo,q.binding]','[m.geometry]')
    leg=change(leg,'measureWalls(q,pts);return hits;','return hits;')
    leg=change(leg,'[label,Math.floor(k%2337/57),k%57,k>=2337?1:0]','[label,i/3]')
    leg=change(leg,'return panels.map(q=>inspect(root,q));','return panels.map(q=>[q.mesh.name,inspect(root,q)]).filter(([,hits])=>hits.length);')
    src=change(src,' const stations=',leg+(here/'sheet309.js').read_text()+' const stations=')
    src=change(src,' function waist294(bottoms){',' function waist294(bottoms,pieces){')
    src=change(src,'   const rec=result[key]??=[0,0,0,0,0,0,0];','''   const group=result[key]??=[0,0,0,0,0,0,0];
   if(Object.hasOwn(pieces,m.name))throw Error('Duplicate lower cut '+m.name);
   const rec=pieces[m.name]=[0,0,0,0,0,0,0];''')
    src=change(src,'   rec[6]++;','''   for(let i=0;i<n;i++){
    const delta=world[i].distanceTo(world[i+n])-rest[i].distanceTo(rest[i+n]);
    rec[6]=Math.max(rec[6],1000*Math.abs(delta));
   }
   for(let i=0;i<4;i++)group[i]=Math.max(group[i],rec[i]);
   group[4]+=rec[4];group[5]+=rec[5];group[6]++;''')
    src=change(src,'  const rows=[];\n  const times=', '  const rows=[],sheet=sheet309();\n  const times=')
    src=change(src,'   rows.push({t,fitMs,hits,','''   const pieces={},waist=waist294(bottoms,pieces);
   const lower=bottoms.filter(q=>Object.hasOwn(pieces,q.mesh.name));
   if(lower.length!==45)throw Error('Unexpected lower panel count');
   const thighs=thighs309(lower);
   sheet.sample(rows.length,times.length-1);
   rows.push({t,fitMs,hits,pieces,thighs,''')
    src=change(src,'waist:waist294(bottoms)','waist')
    return change(src,'results.push({id,name:c.name,duration:c.duration,rows})','results.push({id,name:c.name,duration:c.duration,rows,sheet:sheet.jpeg()})')

def runner():
    src=(base/'coverage.cjs').read_text().replace('19107/','19109/')
    return change(src,'  rows.push(...result);',"""  if(result.length!==1)throw Error('Require a full dense motion');
  const clip=result[0],image=Buffer.from(clip.sheet,'base64');
  if(image.length<2000||image[0]!==255||image[1]!==216)throw Error('Missing dressed sheet');
  fs.writeFileSync(path.join(process.env.OUT,i+'.jpg'),image,{flag:'wx'});
  delete clip.sheet;
  rows.push(...result);""")

def verify(stage=False):
    receipt()
    if digest(room/'studio.js')!=player:raise ValueError('309 player changed')
    for name,src in [('coverage.js',probe()),('coverage.cjs',runner())]:
        if stage:(room/name).write_bytes(src.encode())
        if (room/name).read_text()!=src:raise ValueError(name)

if __name__=='__main__':verify(True)

class PieceProgress(WaistProgress):
    def __init__(self):
        super().__init__()
        self.entries=[]
        self.clean=0
        from compare289 import read
        self.pieces=read(room,'chr_run')['cuts']

    def record(self,clip):
        super().record(clip)
        rows=clip['rows']
        peaks=[(0.,'',0)]*7
        flags=[0]*5
        for j,r in enumerate(rows):
            if r['pieces'].keys()!=self.pieces.keys():raise ValueError('Incomplete panel set')
            groups={}
            for name,x in r['pieces'].items():
                if len(x)!=7 or not all(math.isfinite(y) and y>=0 for y in x):raise ValueError(name)
                key=name if name.startswith(('Prayer_slip','Pennant')) else self.pieces[name]['part']
                groups.setdefault(key,[]).append(x)
                for k,y in enumerate(x):
                    if y>peaks[k][0]:peaks[k]=(y,name,j)
            for key,a in readings(r):
                cuts=groups[key]
                values=[max(x[i] for x in cuts) for i in range(4)]+[sum(x[i] for x in cuts) for i in (4,5)]+[len(cuts)]
                if values!=a or abs(max(x[6] for x in cuts)-r['bottoms'][key][1])>1e-6:
                    raise ValueError('Panel metrics disagree with group '+key)
                flags[0]+=a[4];flags[1]+=a[5]
            flags[2]+=sum(len(h) for _,h in r['thighs'])
            flags[3]+=sum(len(h) for h in r['hits'])
            flags[4]+=sum(w['opposed']+w['reversed'] for w in r['walls'])
        self.clean+=not any(flags[:4])
        self.entries.append((clip['name'],len(rows),peaks,flags))

    def update(self,job):
        details=super().update(job)
        if not self.entries:return details
        cells=['<h2>逐片量測與穿著畫面</h2>',
               f'<p>下身翻面、對折、穿腿和袖穿臂四項皆零　{self.clean} / {len(self.entries)}。袖布內襯另列。這是數值篩查，仍需視覺驗收。</p>',
               '<p>點動作名稱查看穿著畫面。橫向為起始、四分之一、中段、四分之三及結尾，縱向為正面、側面及斜後方。誤差為最大絕對值，單位為毫米。</p>',
               '<div style="overflow:auto;max-height:65vh"><table><tr><th>動作</th><th>姿勢</th><th>翻面</th><th>對折</th><th>穿腿</th><th>穿臂</th><th>袖內襯翻向與對折</th><th>外長</th><th>內長</th><th>外寬</th><th>內寬</th><th>厚度</th></tr>']
        for i in reversed(range(len(self.entries))):
            name,count,peaks,flags=self.entries[i]
            if not (job/f'{i}.jpg').is_file():raise ValueError('Missing review sheet')
            values=''.join(f'<td>{v}</td>' for v in flags)
            for k in (0,1,2,3,6):
                x,p,j=peaks[k]
                values+=f'<td title="{escape(p)} · {j}">{x:.5f}</td>'
            cells.append(f'<tr><td><a href="{i}.jpg" target="_blank">{escape(name)}</a></td><td>{count}</td>{values}</tr>')
        return ''.join(cells)+'</table></div>'+details
