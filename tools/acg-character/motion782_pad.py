from motion782_body import *
from motion434_screen import fk,skin_mesh
from motion742_check import linear
_,d,a=rig.read(rig.SRC/'amemori_sumiha.glb')
q=dict(np.load(OUT/'body'/(K+'_133.npz')))
m,delta=fk(d,a,q)
joints,p,n,c,idx,j,w=skin_mesh(d,a)
keep=p[:,1]>.4
mat=linear(joints,p[keep],j[keep],w[keep])
gaps=[]
for i,(o,M) in enumerate(zip(q['origin'],q['rotation'])):
 v=mat@np.stack([delta[b][i,:3].T for b in joints]).reshape(-1,3)
 x=(v-o)@M
 pad=x[(abs(x[:,0]) <.0275)&(abs(x[:,2]+.186)<.057)]
 gaps.append(1000*(.099-pad[:,1].max())if len(pad)else np.nan)
print(np.round(gaps[::4],1),min(gaps),max(gaps))
