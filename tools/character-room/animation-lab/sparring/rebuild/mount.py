"""Weapon-space targets, grasp constraints, releases and recoveries in metres."""
from pose import *
from scipy.interpolate import PchipInterpolator

def ray(yaw,elev):
    y,p=np.deg2rad(yaw),np.deg2rad(elev)
    return col(np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p))
def shaft(yaw,elev,roll):
    axis=ray(yaw,elev)
    edge=ray(yaw+90,elev*0)
    n=np.cross(axis,edge)
    edge=edge*np.cos(np.deg2rad(roll))[:,None]+n*np.sin(np.deg2rad(roll))[:,None]
    return axes(axis,edge)
def arm_matrix(s,axis,v):
    # Keep the index finger toward the top, with a stable wrist at a parallel thrust.
    return grip_frame(s,axis,v+col(0*v[:,0],-.16,.10))
def key(name,idx=0):
    return [k for k in PROPS if k.split('-')[0].removeprefix('Kit')==name][idx]
def emit(items,k,xyz,mat,scale=1):
    if np.ndim(scale)==0:scale=np.full((len(mat),1),scale)
    if scale.ndim==1:scale=scale[:,None]
    items[k]=np.c_[xyz,quat(mat),scale]
def newrod():
    # Unit Y cylinder. Animated endpoints use separate non-uniform scale channels.
    ids=[]
    for j in range(8):
        b=(j+1)%8;ids.extend([j,b,j+8,b,b+8,j+8])
    v=np.array([[.003*np.cos(j*np.pi/4),h,.003*np.sin(j*np.pi/4)] for h in (0,1) for j in range(8)])
    def enc(a,d='<f'):return base64.b64encode(np.array(a,dtype=d).tobytes()).decode()
    for k in ['lineA','lineB','lineC']:
        PROPS[k]=dict(vertices=enc(v),index=enc(ids,'<u4'),color=enc(np.tile([.22,.29,.39],(16,1))))
newrod()
def cord(items,k,a,b):
    y=b-a;length=norm(y)
    q=aim(np.array([0,1,0]),y+np.array([1e-7,0,0]))
    emit(items,k,a,q,col(1,np.maximum(.0001,length),1))
def held(q,p,j,s,center,axis,guide,openness=0):
    mat=arm_matrix(s,axis,guide)
    return bind_hand(q,p,j,s,center,mat,openness)
def pair(q,p,o,axis,offsets,mats,control=False):
    # Solve the intersection of both reach volumes in weapon space.
    error=0
    for step in range(16 if control else 9):
        if control and step<9:
            for j,s,delta,frame in zip((37,14),(-1,1),offsets,mats):
                wrist=o+delta-palm_offset(frame,s)-p[:,j-2]
                o[:,2]+=np.maximum(.118-wrist[:,2],0)
        for j,s,delta,frame in zip((37,14),(-1,1),offsets,mats):
            base=p[:,j-2];v=o+delta-palm_offset(frame,s)-base
            o-=unit(v)*np.maximum(0,norm(v)-.457)[:,None]
            o+=unit(v)*np.maximum(0,.101-norm(v))[:,None]
    for j,s,delta,frame in zip((37,14),(-1,1),offsets,mats):
        actual=bind_hand(q,p,j,s,o+delta,frame)
        error=max(error,float(norm(actual-o-delta).max()))
    return o,error
def project(i,role,u,q,hip,a,recipe=None):
    f=families[i];act=role in ['attack','follow'];dash=role=='follow'
    k=key(tools[i],(i-26)//2 if f=='pistols' else 0) if f!='fist' else 'Fist'
    n=len(u);z=u*0;onev=1+z
    if f in guns:
        # Turn the off-side shoulder toward the fore-end while leaving gaze along the ray.
        desired=spin(5+3*np.sin(np.pi*u),-30+u*0,0)
        for j in (4,11,34):
            q[:,j]=blend(q[:,j],desired,(.59 if not recipe else .31))
    p=fk(q,hip);mid=(p[:,12]+p[:,35])*.5
    right,left=p[:,35],p[:,12]
    # Separate timings for the blocking recoil, parry, impact and return.
    defensive=role in ('guard','block','parry')
    g=(ramp(u,0,.23)*(1-ramp(u,.74,1))) if defensive else z
    absorb=peak(u,.32,.44,.69) if role=='block' else z
    parry=peak(u,.24,.46,.74) if role=='parry' else z
    hurt=peak(u,.18,.38,.81) if role=='hit' else z
    entry=peak(u,.02,.34,.84) if role=='evade' else z
    w=peak(a,.025,.295,.515) if act else z
    thrust=peak(a,.29,.54,.88) if act else z
    recover=peak(a,.55,.695,.975) if act else z
    aimtime=(ramp(a,.06,.405)*(1-ramp(a,.695,.975))) if act else z
    recoil=peak(a,.529,.586,.756) if act else z
    forward=col(z,0,1);up=col(z,1,0);side=col(onev,0,0)
    items={};err=0;mode='shot' if f in ranged else 'throw' if f in throws else 'melee'
    at=.54;effective=None;origin=None
    def curve(values,knots=(0,.15,.30,.419,.54,.675,.82,1)):
        return PchipInterpolator(knots,values)(a) if act else z+values[0]
    def use(t):return t[:,None]
    if f in heavy:
        rev=-1 if dash and f in ('hammer','axe','scythe') else 1
        is_stab=f=='spear' or dash and f in ['banner','staff']
        chop=f in ['hammer','axe'] and not dash or f=='great' and dash
        if is_stab:
            yaw=curve([-12,-16,-33,-12,1,4,-9,-12])
            el=curve([15,20,26,11,1,-4,12,15])
            face=z+72
        elif chop:
            yaw=curve([-29,-52,-34,-14,0,14,30,-29])
            el=curve([32,65,119,71,1,-32,13,32])
            face=onev*90
        else:
            yaw=curve([-31,-65,-103,-78,0,83,96,-31])*rev
            el=curve([26,46,60,33,2,-21,10,26])
            face=onev*(18 if rev==1 else 162)
        if f=='banner' and not dash:el+=14*w
        yaw=mix(yaw,74+32*parry,g)+11*hurt-13*entry
        el=mix(el,21+20*parry,g)+6*absorb+12*entry
        if recipe:
            mass=recipe[0]
            el+=w*(6 if not is_stab else -9)-recover*min(4.,mass*3)
            yaw+=(-8*w+9*recover)*rev
            if chop:face=z-90
            elif not is_stab:face+=rev*(11*thrust+7*recover)
            if defensive:yaw=mix(yaw,87+36*parry,g)
        mat=shaft(yaw,el,face)
        h=mat[:,:,1]
        spread=({'great':.158,'hammer':.321,'axe':.30,'scythe':.275,'banner':.33,'staff':.32,'spear':.335}[f]+z)
        if f in ('hammer','axe'):spread-=.138*aimtime
        if f=='great':
            rear=.085+z;front=-.076+z
            spread=rear-front
        else:
            rear=({'scythe':-.152,'spear':-.39,'staff':-.32,'banner':-.38}.get(f,-.308))+z
            front=rear+spread
        center=mid+col(-.056-.17*w+.14*recover+.055*thrust,-.218+.19*w+.128*thrust+.05*g-.073*recover,
                       .286+.087*thrust-.074*w-.076*absorb+.04*g+.02*parry)
        center+=.10*((p[:,14]+p[:,37])*.5-mid-[0,-.22,.26])
        if chop and f=='great':center+=col(-.093*w,0,.083*w)
        support_shift=0*h
        if recipe:
            center+=col(-.054*w+.025*recover,-.036*absorb+.026*w,.048*thrust-.042*w-.026*absorb)
            if defensive and f=='great':
                front=front+.442*g
                support_shift=mat[:,:,0]*use(.041*g+.102*np.sin(np.pi*g))
                center+=col(-.064*g,.049*g,.006*g)
            if f in ('hammer','axe'):
                front+=.052*(1-aimtime)+.036*g
            if f=='spear':center+=col(.055*thrust,.024*thrust,.044*thrust)
        dirs=[arm_matrix(s,h,col(-s*.36+z,.055,1)) for s in (-1,1)]
        o,err=pair(q,p,center-h*use((rear+front)/2),h,[h*use(rear),h*use(front)+support_shift],dirs,recipe is not None)
        if recipe and f=='great' and defensive:fingers(q,14,1,dirs[1],g*.78)
        emit(items,k,o,mat)
        dist=dict(great=1.47,hammer=.816,axe=.796,spear=1.51,staff=1.19,banner=1.48,scythe=1.37)[f]
        edge_dist=dict(hammer=.19,axe=.21,scythe=.25).get(f,0)
        effective=o+dist*h+mat[:,:,2]*edge_dist;origin=o+h*(.27 if f!='spear' else .63)
    elif f in one:
        for s,j in [(-1,37),(1,14)]:
            if s==1 and f!='dual':
                if f in shields:
                    shield=key({'shield':'560shield','sword':'548shield','hatchet':'542shield'}[f])
                    target=left+col(.12-.15*g+.11*thrust+.14*parry,-.178+.132*g-.09*thrust,.248+.152*g-.084*absorb+.042*parry)
                    if recipe:target+=col(.068*thrust+.058*recover-.034*g,.036*g,-.084*thrust-.052*absorb+.057*parry)
                    mat=spin(4-12*g,31-30*g+52*parry+21*thrust,7*g)
                    palm=held(q,p,j,s,target,mat[:,:,1],forward)
                    emit(items,shield,palm,mat)
                else:
                    free=left+col(.18+.1*thrust,-.158+.064*g,.20+.137*g-.11*thrust)
                    held(q,p,j,s,.73*free+.27*p[:,14],up,forward,.45)
                continue
            reverse=dash and f!='dual'
            stab=(f=='knife' and not dash) or (f in ('shield','dual') and dash)
            shift=.08 if s==1 else 0
            lunge=peak(a,.26+shift,.54+shift,.89+shift) if act else z
            if stab:
                yaw=curve([43,26,22,14,2,7,14,43])*s
                el=curve([31,26,7,-10,2,12,20,31])
            elif f=='hatchet' and not dash:
                yaw=curve([-42,-71,-51,-26,1,23,32,-42])
                el=curve([30,60,112,52,6,-38,-5,30])
            else:
                yaw=curve([38,76,116,79,-2,-84,-36,38])*s*(-1 if reverse else 1)
                el=curve([33,48,43,25,1,-21,14,33])
            if f=='dual' and act:
                yaw+=s*13*lunge;el+=s*12*lunge
            yaw=mix(yaw,s*(38+13*parry),g);el=mix(el,64+14*parry,g)+13*entry
            if recipe:
                yaw+=s*(7*w-8*recover)
                el+=6*w-4*recover+11*parry
            mat=shaft(yaw,el,z+(88 if f=='hatchet' else 162 if reverse or s==1 else 18))
            h=mat[:,:,1];base=p[:,j-2]
            c=base+col(s*(.092+.19*w-.148*lunge-.239*recover-.05*g),
                       -.205+.212*w+.13*lunge+.16*g-.085*recover,.29-.156*w+.18*lunge+.059*g-.05*absorb)
            if f=='knife':c+=col(-.09*w,0,.07*w)
            if recipe:c+=col(s*(.06*w+.043*recover),-.043*recover+.013*g,.045*lunge-.048*absorb)
            c+=.14*(p[:,j]-base-[0,-.19,.18])
            palm=held(q,p,j,s,c,h,col(-s*.34+z,.08,1))
            name=key('613left' if s==1 else '613right') if f=='dual' else k
            emit(items,name,palm,mat)
            if s==(-1 if f!='dual' or not dash else 1):
                k=name;effective=palm+h*dict(shield=1.14,sword=1.14,hatchet=.72,dual=.54,knife=.54)[f]
                origin=palm+.08*h
    elif f in guns or f=='blow':
        # Both palms follow one rigid frame. The firing hand and forward stock have independent stations.
        height={'lmg':.019,'shotgun':.035,'sniper':.095,'marksman':.081,'rocket':.075,'smg':.038,'blow':.106,'mortar':.032}.get(f,.054)
        arc=i in [21,34,35];kick={'shotgun':11,'rocket':9,'mortar':13,'smg':4,'lmg':5,'harpoon':7,'blow':.7}.get(f,6)
        aim_elev=27 if arc else 0
        yaw=-13*(1-aimtime)+1.7*aimtime+7*hurt-55*g+39*parry-12*entry
        el=-30*(1-aimtime)+aim_elev*aimtime+kick*recoil+35*g+12*hurt
        if f=='blow':yaw=mix(yaw,2+z,aimtime)
        if f in ['smg','lmg']:el+=recoil*2.5*np.sin(a*110)
        if recipe:
            kick2={'smg':2,'shotgun':6,'lmg':3,'sniper':4,'rocket':5,'scatter':6,'harpoon':3,'blow':0}.get(f,2)
            el+=kick2*recoil+.9*recover+6*parry
            yaw+=5*entry-8*g+6*parry
        if f in guns:
            # Butt sits outside the helmet. The forward (left) hand crosses toward +X in guard.
            yaw=11*(1-aimtime)+3.5*aimtime+8*hurt+60*g-26*parry+7*entry
            el+=13*(1-aimtime)-14*g
        mat=spin(-el,yaw,-7*(1-aimtime)+parry*20)
        h=mat[:,:,2]
        support={'smg':.18,'rocket':.256,'shotgun':.225,'lmg':.265,'blow':.193,'harpoon':.27,'sniper':.248}.get(f,.24)
        cent=mid+col(-.074-.045*aimtime+.046*g,-.157+(.157+height)*aimtime+.128*g-.08*hurt,
                     .245+.039*aimtime-.042*recoil+.06*g-.051*absorb)
        if f=='blow':cent+=col(.061*aimtime,0,.069*aimtime)
        if recipe:
            cent+=col(-.028*aimtime,.03*g-.026*recoil,-.032*recoil-.018*absorb)
            if f in ['sniper','marksman','rocket','lmg']:cent+=col(-.031*aimtime,-.044*aimtime,-.012*aimtime)
            if f=='blow':cent+=col(.03*aimtime,.018*aimtime,-.025*aimtime)
        cent+=.074*(p[:,37]-right-[0,-.1,.17])
        if recipe and act and f=='harpoon':
            pull=peak(a,.665,.82,.97)
            cent+=col(-.037*pull,-.05*pull,-.079*pull)
        if f in guns:
            support=np.minimum(support,(.128 if f=='rocket' else .152)+.05*g[:,None])
            cent+=col(-.023*(1-g),-.043*(1-aimtime),-.017+.036*g)
            normal=mat[:,:,0]
            head=p[:,6]+mul(q[:,6],[0,.099,.006])
            margin={'rocket':.214,'sniper':.166,'marksman':.166,'harpoon':.185,'smg':.15}.get(f,.174)
            cent-=normal*use(np.maximum(0,margin-dot(head-cent,normal)))
        offsets=[0*h,support*h+mat[:,:,1]*(.045 if f!='blow' else 0)]
        mats=[grip_frame(-1,mat[:,:,1],h+side*.2),grip_frame(1,h,up*.5+side*.85)]
        o,err=pair(q,p,cent-(offsets[0]+offsets[1])*.5,h,offsets,mats,recipe is not None)
        muzzle=floats(PROPS[k]['vertices']).reshape(-1,3)
        tip=muzzle[muzzle[:,2]>=muzzle[:,2].max()-.012].mean(0)
        effective=o+mul(mat,tip)
        if f=='blow':
            front=o+h*.434
            emit(items,k,o,axes(-h,up))
            travel=ramp(a,.54,.87)*3.6 if act else z
            emit(items,key('628dart'),front+h[np.argmin(np.abs(a-.54))]*use(travel),axes(h,up),1-ramp(a,.85,.865) if act else onev)
            effective=front
        else:emit(items,k,o,mat)
        if f=='harpoon':
            dist=peak(a,.534,.696,.953)*2.95 if act else z
            end=effective+h*use(.05+dist)
            emit(items,key('633target'),end,mat)
            cord(items,'lineA',effective,end)
    elif f in sidearm:
        preferred=1 if f=='pistols' and i%2==0 else -1
        for s,j in [(-1,37),(1,14)]:
            base=p[:,j-2];shoot=s==preferred
            if s==1 and f!='pistols':
                target=base+col(.11-.16*g,-.177+.164*g,.224+.111*g)
                held(q,p,j,s,target*.79+p[:,j]*.21,up,forward,.25)
                continue
            aimed=aimtime if shoot else aimtime*.36
            impulse=recoil if shoot else z
            el=-27*(1-aimed)+(26 if i in [30,31] else 0)*aimed+(13 if f=='revolver' else 7)*impulse+g*68
            if recipe:el+=(4.7 if f=='revolver' else 2.1)*impulse+8.5*parry
            mat=spin(-el,s*(12-16*aimed)+parry*31,(-s)*(6+14*g))
            target=base+col(s*(.086-.16*aimed-.076*g),-.22+.277*aimed+.163*g,.29+.179*aimed-.064*impulse-.046*absorb)
            if recipe:
                target+=col(s*(.07*g+.038*entry),-.034*impulse+.02*g,-.038*impulse-.027*g)
                if i in (28,29):target+=col(s*.066*aimtime,.048*recoil,-.06*aimtime)
            target+=.16*(p[:,j]-base-[0,-.14,.22])
            palm=held(q,p,j,s,target,mat[:,:,1],mat[:,:,2])
            name=key('612left' if s==1 else '612right',(i-26)//2) if f=='pistols' else k
            emit(items,name,palm,mat)
            if shoot:
                k=name;v=floats(PROPS[k]['vertices']).reshape(-1,3)
                effective=palm+mul(mat,v[v[:,2]>v[:,2].max()-.009].mean(0))
    elif f=='bow':
        at=.568
        lift=aimtime
        draw=(ramp(a,.16,at)*(1-ramp(a,at,.617))) if act else z
        el=-10+lift*(37 if i==17 else 11)+3*recoil
        mat=spin(-el,10-17*lift,-23*(1-lift)+(24 if i==16 else 4)*lift+21*g)
        axis=mat[:,:,1];h=mat[:,:,2]
        bow=left+col(.075-.081*lift-.088*g,-.187+.244*lift+.17*g,.292+.153*lift+.092*g)
        bow+=.137*(p[:,14]-left-[0,-.08,.31])
        if recipe:bow+=col(.04*g-.018*lift,.026*lift,.035*lift-.022*absorb)
        bow[:,1]=np.maximum(.791,bow[:,1])
        palm=held(q,p,14,1,bow,axis,h)
        o=palm-.007*mat[:,:,0]
        emit(items,k,o,mat);emit(items,key('grip'),o,mat)
        rest=o+mul(mat,[.026,.067,-.251])
        desired=rest-use(.233*draw)*h-use(.124*draw)*side
        desired[:,2]=np.maximum(desired[:,2],right[:,2]+.133)
        if recipe:desired+=col(-.043*draw,.013*draw,.014*draw)
        desired[:,0]=np.minimum(desired[:,0],p[:,6,0]-.132)
        relaxed=right+col(-.077-.106*recoil,-.207+.27*g+.25*recover,.245+.086*g)
        string=held(q,p,37,-1,mix(relaxed,desired,aimtime*(1-ramp(a,.569,.626))),up,forward,0)
        center=mix(rest,string,draw)
        cord(items,'lineA',o+mul(mat,[.025,.711,-.246]),center)
        cord(items,'lineB',center,o+mul(mat,[.025,-.713,-.237]))
        axisarrow=unit(o+mul(mat,[.024,.067,.01])-center)
        arrow=axes(axis,axisarrow)
        release=ramp(a,.571,.853) if act else z
        arrow_origin=center-mul(arrow,[.026,.067,-.449])+use(3.85*release)*h
        for part in ['shaft','tip','fletching']:emit(items,key(part),arrow_origin,arrow,1-ramp(a,.82,.85) if act else onev)
        effective=o+mul(mat,[.026,.067,.31])
    elif f in throws:
        at=.542
        wind=peak(a,.01,.34,.57) if act else z
        palm=right+col(-.145-.12*wind+.275*thrust+.19*recover,
                       -.21+.39*wind+.271*thrust+.186*g,.24-.47*wind+.231*thrust-.044*absorb)
        if recipe:palm+=col(-.05*wind+.066*recover,.047*wind+.017*g,.03*thrust-.038*wind)
        palm+=.22*(p[:,37]-right-[0,-.11,.13])
        if f=='boom':
            palm[:,0]-=.095*peak(a,.235,.433,.60) if act else 0
        catch_end=.89
        if recipe and act:
            if f=='boom':
                # Open fingers until arrival and cushion the return. Reach is inferred.
                take=peak(a,.704,.919,1)
                palm+=col(-.089*take,.472*take,.081*take)
                catch_end=.966
            if f=='chain':
                feed=peak(a,.51,.718,.856)
                pull=peak(a,.72,.865,1)
                palm+=col(-.18*pull,.158*feed+.119*pull,.163*feed-.093*pull)
        palm=held(q,p,37,-1,palm,up,forward,ramp(a,at,.63)*(1-ramp(a,.914 if recipe else .73,catch_end)) if act and f=='boom' else 0)
        support=held(q,p,14,1,left+col(.116+.138*wind,-.186+.183*g,.225+.15*wind+.096*g),up,forward)
        flight=peak(a,.54,.732,.944) if act else z
        angle=ramp(a,.53,.944)*720 if act else z
        if f=='boom':
            mat=spin(6+angle,-12+angle,8+78*thrust)
            # Outbound and return curves share exact hand contact at their endpoints.
            end=palm+col(.34*flight*np.sin((a-.71)*14),.19*flight,2.66*flight)
            emit(items,k,end,mat);effective=end
        elif f=='chain':
            emit(items,k,support,spin(58+23*parry,12+z,0))
            emit(items,key('627spool'),palm,spin(z,0,0))
            end=palm+col(-.145-.22*wind,-.247+.32*thrust+.31*flight,.125+2.09*flight)
            end[:,1]=np.maximum(end[:,1],.07)
            if recipe and act:
                end+=col(-.166*feed,.164*feed,.05*feed)
            k=key('627weight');emit(items,k,end,spin(angle,0,z))
            cord(items,'lineA',palm,end);effective=end
        else:
            turn=2*np.pi*ramp(a,.09,.52) if act else z
            emit(items,k,palm,spin(z,0,0))
            end=palm+col(-.088,-.273*np.cos(turn),.29*np.sin(turn)+.059)
            end[:,1]=np.maximum(end[:,1],.062)
            far=end+col(.08,.17,3.1)*use(ramp(a,.54,.793) if act else z)
            k=key('633stone');emit(items,k,far,spin(angle,0,0),1-ramp(a,.795,.838) if act else onev)
            emit(items,key('633pouch'),end,spin(z,0,0))
            for off,part in [(-.024,'lineA'),(.024,'lineB')]:cord(items,part,palm+off*up,end+off*side)
            effective=far
    else:
        for s,j in [(-1,37),(1,14)]:
            point=p[:,j];guard=p[:,j-2]+col(-s*.081+s*.086*parry,.031+.044*g,.272+.104*g-.076*absorb)
            active=s==(1 if dash else -1)
            target=mix(guard,gaussian_filter1d(point,1.25,axis=0),(.52 if active else .32)*(1-g))
            if active and act:target=mix(target,p[:,j-2]+col(-s*.134,-.025,.521),thrust)
            if recipe:target+=col(s*(.046*g+.031*w),.027*g+.019*thrust,-.029*absorb+.035*thrust)
            hand=grip_frame(s,up,forward)
            center=bind_hand(q,p,j,s,target,hand)
            if active:effective=center+.048*forward
    return items,err,k,mode,at,effective,origin

