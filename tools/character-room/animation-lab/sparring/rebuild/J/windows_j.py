"""Break down residual material travel into contiguous ground intervals."""
from common_j import *
from stance9 import ranges9
import csv
def run():
    output=[]
    for stem in BASES:
        w=config(stem)
        for route,k in w.roles.items():
            if w.parent[k]['slip']<32:continue
            x,e=read(w,k,True);p,q,o,m=dense(x);f=footprint(p,q)
            for j,(v,mask,ix,gap) in enumerate(f):
                d=norm(slips(v,ix))*1000
                for a,b in ranges9(mask):
                    if d[a:b].sum()<2:continue
                    output.append(dict(stem=stem,name=k,route=route,foot=['left','right'][j],tickIn=a/2,tickOut=b/2,slipMm=d[a:b].sum(),worstMm=d[a:b].max(),tickMax=(a+d[a:b].argmax())/2,hipMinM=p[a:b,1,1].min(),hipMaxM=p[a:b,1,1].max(),otherGroundedPercent=100*f[1-j][1][a:b].mean()))
    for r in output:
        if r['name']=='evade' and r['stem'] in ('axe_2h','axe_hammer_2h','sword_2h') and r['slipMm']>8:print(*[round(z,2) if not isinstance(z,str) else z for z in r.values()])
    with (ROOT_J/'support-windows.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        writer=csv.DictWriter(fp,fieldnames=output[0].keys());writer.writeheader();writer.writerows(output)
if __name__=='__main__':run()
