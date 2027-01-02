from common_k import *
from roll_j import excursion
def flex(x,amount):
    p=points(x);j=9;hip=p[:,7];chord=p[:,9]-hip
    t=np.arange(len(p));ease=quint((t-46)/13)*quint((64-t))
    delta=ease[:,None]*[.02,0,-1]*amount
    v=chord+delta
    delta[:,1]=-np.sqrt(np.maximum(.0001,dot(chord,chord)-v[:,0]**2-v[:,2]**2))-chord[:,1]
    y=copy7(x);goal=p[:,9]+delta
    hint=hip+mul(aim(chord,goal-hip),p[:,8]-hip)
    leg(y[1],7,hip,goal,hint)
    y[1][ease==0,7:9]=x[1][ease==0,7:9]
    return y

