"""Regularize positive yarn extension by the neighboring tangent response."""
from cloth258 import room as base,ROOT,digest,publish,wasm97,change,hold
from cloth199 import embed_kernel
from check236 import check
from tempfile import TemporaryDirectory
from pathlib import Path
import json,sys
room=ROOT/'rain82cloth260'


def material(folder,mode=2,weight=1,binding=False):
    assert digest(base/'studio.js')=='640031c9747635bca07254596230e72aa75d8163454e590e56dcc6283dfa15a4'
    code=(base/'studio.js').read_text(encoding='utf8')
    k=(base/'weave.c').read_text()
    marker='static void solve182(void){'
    k=change(k,marker,"""// Symmetric positive mobility on a yarn with fixed ends. Penalize
// neighboring displacement differences during extension. Use the original
// constraint gradient for the work and the filtered response for the step.
static double response260(int c,V *g,V *out){
 V q[H]={{0}};
 double inv[H]={0};
 const double w=WEIGHT260;
 for(int r=1;r<H-1;r++){
  inv[r]=1/(1+2*w-w*w*inv[r-1]);
  q[r]=scale(add(tangent182(g[c+r*W],c+r*W),scale(q[r-1],w)),inv[r]);
 }
 double work=1e-12;
 for(int r=H-2;r>=1;r--){
  int i=c+r*W;
  q[r]=add(q[r],scale(q[r+1],w*inv[r]));
  V v=tangent182(q[r],i);
  work+=dot(g[i],v);out[i]=v;
 }
 return work;
}
""".replace("WEIGHT260",str(float(weight)))+marker)
    if mode&1:
        k=change(k,'    if(__builtin_fabs(error)<.00008)break;',"""    if(__builtin_fabs(error)<.00008)break;
    if(error>0)den=response260(c,tmp,tmp);""")
    if mode&2:
        k=change(k,'  for(int sweep=0;sweep<3;sweep++){\n   project182(W,N-W,1,grad,.35*area,.9);',"""  double work[W];
  for(int c=0;c<W;c++)work[c]=response260(c,warp182,tmp);
  for(int sweep=0;sweep<3;sweep++){
   project182(W,N-W,1,grad,.35*area,.9);""")
        k=change(k,'   for(int c=0;c<W;c++)project182(W+c,N-W,W,warp182,col182[c],1);',"""   for(int c=0;c<W;c++){
    double error=col182[c];
    for(int i=W+c;i<N-W;i+=W)error-=dot(warp182[i],delta[i]);
    if(error<=0){project182(W+c,N-W,W,warp182,col182[c],1);continue;}
    double step=clamp(error/work[c],0,.05);
    for(int i=W+c;i<N-W;i+=W)delta[i]=add(delta[i],scale(tmp[i],step));
   }""")
    if binding:
        assert mode==2
        k=change(k,'for(int c=0;c<W;c++)work[c]=response260(c,warp182,tmp);',
                 '''// Additional bending resistance belongs to the doubled binding.
  // The unbound silk still uses its original local membrane response.
  const int tape=W-5;
  for(int c=tape;c<W;c++)work[c]=response260(c,warp182,tmp);''')
        k=change(k,'if(error<=0){project182','if(c<tape||error<=0){project182')
    return embed_kernel(base,folder,code,k,strip_debug=True)


def probe(mode,source=base,tag='impact246',count=3,weight=1):
    with TemporaryDirectory(dir=base) as tmp:
        d=Path(tmp)
        (d/'studio.js').write_bytes(material(d,mode,weight).encode())
        check(d,source,tag,count,diagnostic=True)
        data=json.loads((d/'spread.json').read_bytes())
        rows=[r for s in data['samples'] for r in s['timings205']]
        print('mode',mode,weight, 'contacts',sum(sum(s['after']) for s in data['samples']),
              'peaks',*[round(max(r[k] for r in rows),5) for k in ('now','residual','gauge')],
              'wall',*[sum(r['after'][k] for r in rows) for k in ('thin','reversed','opposed')],
              'angles',[round(r['edge']['turn'],1) for r in rows[::2]],flush=True)
        (base/f'compliance260_{tag}_{mode}_{weight}.json').write_bytes((d/'spread.json').read_bytes())



def stage():
    room.mkdir(exist_ok=True)
    publish(base,room,material(room,2,3),19058,19060)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--probe' in sys.argv:
        for w in (.5,1,2,3,6):probe(2,weight=w)
    else:stage()
