"""Keep all garment vertices independent of pack state."""
from pathlib import Path

def build(s,audit):
    def span(a,b,t=''):
        nonlocal s
        i=s.index(a)
        s=s[:i]+t+s[s.index(b,i):]
    span(' // Compress the supporting fabric',' const result={};view.fit35=result;', ' const point=new V();\n')
    s=s.replace('  resetSeat();','').replace('  result.press=press;','')
    s=s.replace('(navy&&loaded?S(.044,.071,u):S(.018,.057,u))','S(.018,.057,u)')
    span('  if(loaded&&navy){','  if(!loaded)return;')
    span('  // Use private surfaces for pressure.', '  updates.push(dt=>{\n   reach=armReach();','  const previous75=new Map();\n')
    span('   for(const o of cloth)if(o.pressed','   if(!bands.some')
    span('    fitted.push({m,g,profile,pad,leather});','    if(navy&&!pad)for(const item of trim)')
    span('   if(!rain)view.fit35.press();','  });\n }\n\n band63?.();')
    s=s.replace('  const bands=[],cloth=[],trim=[];\n  for(const m of meshes){',"""  const bands=[],cloth=[],trim=[];
  const covers=meshes.filter(m=>name(m)==='Sailor lapel').flatMap(m=>m.children);
  for(const m of new Set([...meshes,...covers])){""")
    s=s.replace('Puffed cotton)$/.test(n)){','Puffed cotton|Lacquer braid)$/.test(n)||/^Hood/.test(m.name)||covers.includes(m)){')

    s=s.replace('    previous75.set(m,pose);',Path(__file__).with_name('seat80.js').read_text(encoding='utf8')+'\n    previous75.set(m,pose);')
    audit=audit.replace("['on']))","['off','on']))").replace('Hood|Jersey|Underlayer','Hood|Collar|Elastic|Selvedge|Undershirt|Balloon sleeve|Puffed cotton|Shoulder facing|Shoulder$|Lacquer braid|Jersey|Underlayer')
    audit=audit.replace('    if(states.length>=2){',"""    if(mode==='on'){
     let max=0;
     for(const [i,p] of cloth.entries()){
      const q=states.at(-1)[i];
      if(q.length!==p.length)throw Error('Cloth topology');
      for(let j=0;j<p.length;j++)max=Math.max(max,Math.abs(q[j]-p[j]));
     }
     record.drift=max*1000;
    }
    if(states.length>=2){""")
    audit=audit.replace('   fit.push({...record,results,contact});','   fit.push({...record,results,contact,edges:v.edge80});')

    s=s.replace("if(!rain)return 0;","")
    s=s.replace("     // Route the return", """     if(!rain){
      const w=S(1.165,1.28,c.y)*(1-S(1.36,1.435,c.y))*S(.005,.070,c.z);
      const dx=-Math.sign(c.x)*reach*w*(navy?.053+.010*(1-S(1.31,1.34,c.y))-.019*S(1.345,1.38,c.y):.062);
      c.x+=dx;for(const a of ring)a.v.x+=dx;
     }
     // Route the return""")
    audit=audit.replace("const times=index", "const times=location.hash==='#quick'?(index===92?[0]:index===94?[.4]:[9/22]):index")
    s=s.replace('const result={};view.fit35=result;',"""const result={pads:objects.filter(o=>name(o.m).startsWith('Harness pad'))};view.fit35=result;""")
    s=s.replace('if(rain){\n      const sign=Math.sign(c.x);',"""if(rain){
      const inset=reach*S(1.20,1.265,c.y)*(1-S(1.32,1.41,c.y))*S(.025,.075,c.z);
      const move=-Math.sign(c.x)*.031*inset;
      c.x+=move;for(const a of ring)a.v.x+=move;
      const sign=Math.sign(c.x);""")
    audit=audit.replace(' return {results,contact};',Path(__file__).with_name('fit80_gap.js').read_text(encoding='utf8')+'\n return {results,contact};').replace('edges:v.edge80','edgeCount:contact.length')
    s=s.replace('   tris.length=index;', '   tris.length=index;\n'+Path(__file__).with_name('field80.js').read_text(encoding='utf8'))
    return s,audit
