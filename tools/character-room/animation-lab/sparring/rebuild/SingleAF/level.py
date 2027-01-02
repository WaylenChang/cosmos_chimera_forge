"""Carry the AD cut through a full sweep while retaining its individual height curve."""
from action_af import *
ENTRY,EXIT=-20,48

def turns(s,q,h,it,c):
    hit=c['event']['tick'];x=np.arange(len(h))-hit
    c['level']=[hit+ENTRY,hit+EXIT]
    # Smoothly feed extra yaw through the contact. Do not change pitch or extension.
    left=peak(x,-76,-29,5)
    right=peak(x,-4,54,119)
    # The off hand is already reaching forward early in the turn.
    # Let it lead the arc and continue beyond the right hand's contact.
    early,late={
        'dagger_wand_1h':(15,11),'sword_1h':(12,10),
        'sword_shield_guard':(13,13),'axe_1h':(13,15),'dual':(21,24)
    }[s]
    for j,start,end,lag in [(35,early,late,47 if s=='dual' else 0),(12,78,82,27)]:
        if j==12 and s!='dual':continue
        arc=-start*left+end*right
        if s=='dual':
            clavicle=-16*left+17*right
            rotate(q,j-1,j,spin(0,clavicle,0))
        rotate(q,j,j+18,spin(0,arc,0))
        if lag:rotate(q,j+2,j+18,spin(0,lag*(.48*left-.52*right),0))
