from pathlib import Path
import json, shutil, subprocess, sys
root = Path(__file__).resolve().parents[2] / 'Art/_incoming/astraArt18/fitting'
src = root / 'tailor39'
dest = root / sys.argv[1]
port = int(sys.argv[2])
if dest.parent != root or not dest.name.startswith('strap') or not 1024 <= port <= 65535:
    raise ValueError('Expected a fresh strap directory and a local port')
def replace(s, a, b):
    if s.count(a) != 1:
        raise ValueError(a)
    return s.replace(a, b)
studio = (src/'studio.js').read_text(encoding='utf8')
studio = replace(studio, '  function support(x,a){\n    const side=Math.sign(x);', """
  // A tensioned band bridges local valleys. Minimize bending across and
  // along the webbing, with unilateral support at the garment crests.
  if(loaded)for(const {lines} of layers){
   for(const l of lines){
    l.band??=new Float64Array(N);
    l.band.set(l.smooth);
   }
   for(let pass=0;pass<32;pass++){
    for(let k=0;k<lines.length;k++){
     const col=pass%2?lines.length-1-k:k,l=lines[col],b=l.band;
     for(let j=2;j<N-2;j++){
      const i=pass%2?N-1-j:j;
      if(!l.h[i])continue;
      let sum=l.h[i]+10*(4*(b[i-1]+b[i+1])-b[i-2]-b[i+2]),weight=61;
      for(let t=Math.max(0,col-2);t<=Math.min(col,lines.length-3);t++){
       const c=t+1===col?-2:1;
       const bend=lines[t].band[i]-2*lines[t+1].band[i]+lines[t+2].band[i];
       sum+=c*(c*b[i]-bend);
       weight+=c*c;
      }
      b[i]=Math.max(l.h[i]-.00015,sum/weight);
     }
    }
   }
  }
  function support(x,a,band=false){
    const side=Math.sign(x);""")
studio = replace(studio,'const at=l=>l.smooth[j]+(l.smooth[j+1]-l.smooth[j])*(t-j);',
                 'const at=l=>{const v=band?l.band:l.smooth;return v[j]+(v[j+1]-v[j])*(t-j)};')
studio = replace(studio,'const radius=support(x,a)+.005+thick;', 'const arc=support(x,a,true);\n    const seat=navy?arc:Math.max(arc,support(x,a)-.0016*S(-1.15,-.7,a));\n    const radius=seat+.0045+(navy?0:.0016*(1-S(-.65,-.25,a)))+(strap ? .64*thick : thick-.001);')
studio = replace(studio,'const base=h+loft;', 'const base=(loaded?Math.max(h,support(x,a,true)):h)+loft;')
dest.mkdir()
(dest/'studio.js').write_text(studio,encoding='utf8',newline='\n')
subprocess.run(['node', '--check', dest/'studio.js'], check=True)
for role in ('roen','yeh_chengxi','amemori_sumiha'):
    shutil.copyfile(src/(role+'.glb'),dest/(role+'.glb'))
for file in ('audit.cjs','verify.cjs'):
    (dest/file).write_text(replace((src/file).read_text(encoding='utf8'),':18381/',f':{port}/'),encoding='utf8')
audit = (src/'audit.js').read_text(encoding='utf8')
audit = replace(audit,'for(const s of straps)for(const g of garments){','for(const s of straps)for(const g of garments.concat(wear)){')
(dest/'audit.js').write_text(audit,encoding='utf8')
(dest/'stage.json').write_text(json.dumps(dict(port=port)))

