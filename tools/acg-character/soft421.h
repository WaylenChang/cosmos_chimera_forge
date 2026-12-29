// Keep the supported elbow sweep, but allow the existing two-wall solver
// and its damped corner mode to turn each free material strip independently.
static V guide[L],tip420;
static double loose420;
static void guide420(double upright){
 // When the wrist hangs below the elbow the forearm occupies the
 // descending span. Release only the portion that can turn away from it.
 V arm=unit(sub(joints[2],joints[1]));
 V upper=unit(sub(joints[1],joints[0]));
 // An inclined torso can clear the vertical path even when both arm
 // segments point down. Retain the existing contact sweep at the flank.
 loose420=1-smooth(.69,.93,upright)*smooth(.28,.69,-arm.y)*smooth(.48,.80,-upper.y);
 tip420=q[0];
 for(int i=7*57;i<L;i++)guide[i]=lerp416(q[i],q[i+L],.5);
}
static void free420(void){

 // Filter across the loose warp before taking a local tangent.
 for(int i=7*57;i<L;i++){
  int c=i%57;
  V avg=guide[i];
  for(int j=2;j<=8;j+=2){
   V a=guide[i-(c<j?c:j)],b=guide[i+(c>56-j?56-c:j)];
   avg=add(avg,add(a,b,1),1);
  }
  normal[i]=add((V){0},avg,1./9);
 }
 for(int c=0;c<57;c++){
  V last={0},center={0};
  for(int r=9;r<=40;r++){
   int i=57*r+c;
   V p=lerp416(q[i],q[i+L],.5);
   if(r==9){last=center=p;continue;}
   V delta=sub(p,last);
   last=p;
   double release=smooth(.115,.235,span[i])*smooth(0,26,c);
   V tangent=unit(sub(normal[i+(r<39?114:r<40?57:0)],normal[i-114]));
   // Continue the integrated fold past the supported crown. At a hanging
   // flank the sleeve must turn down even when the elbow plane is horizontal.
#ifdef FREE_HEM_422
   // Increase the downward bias only past the elbow where the projected
   // tangent would otherwise carry the binding away from the wrist.
   double bias=.35+.63*loose420*smooth(.16,.30,span[i]);
   V fall=unit(add(tangent,(V){0,-1,0},bias));
#else
   V fall=unit(add(tangent,(V){0,-1,0},.35));
#endif
   V direction=unit(lerp416(unit(delta),fall,release*(.54+.41*loose420)));
   center=add(center,direction,len(delta));
   V half=sub(q[i],p);
   // Rotate the cross section with the bent mid-surface, preserving loft.
   V before=unit(delta);
   V rot=cross(before,direction);
   half=add(add(half,cross(rot,half),1),cross(rot,cross(rot,half)),1/max(.06,1+dot(before,direction)));
   q[i]=add(center,half,1);
   q[i+L]=add(center,half,-1);
  }
 }
}

// Check the whole loose pleat against both current tapered thigh axes.
// A smooth panel response avoids a different hinge at each folded edge.
static double loaded420(int n,int w,double gap){
 double depth=-1;
 for(int k=0;k<4;k+=2){
  V axis=sub(legs[k+1],legs[k]);
  double inv=1/max(1e-8,dot(axis,axis));
  for(int i=w;i<n;i++){
   V d=sub(q[i],legs[k]);
   double t=max(0,min(1,dot(d,axis)*inv));
   double r=.096-.044*t+.5*gap;
   depth=max(depth,r-len(add(d,axis,-t)));
  }
 }
 return smooth(-.018,.012,depth);
}
static V pleat420(V p,V goal,V radial,double pressure,double s,double load,double lift){
 double u=smooth(.06,.27,s);
 V tangent={radial.z,0,-radial.x},res=sub(p,goal);
 double shear=dot(tangent,res);
 // Sliding a heavily supported hem can steer the edge back into the thigh.
 double free=1-smooth(-.94,-.79,lift)*load;
#ifdef FREE_HEM_422
 // Preserve the support when a raised thigh takes the panel load.
 double yield=free*(1-smooth(-.78,-.42,lift));
 V slide=add(goal,tangent,u*max(-.046,min(.046,shear))*(.88*free+.22*yield));
 return lerp416(p,slide,pressure*(.10+.90*load)*(1-.38*u*yield));
#else
 V slide=add(goal,tangent,u*max(-.046,min(.046,shear))*1.14*free);
 return lerp416(p,slide,pressure*(.04+.96*load)*(1-.26*u*free));
#endif
}
// Integrate a bounded shear correction across the width. Recover the
// warp/weft angle of the cut without imposing the rest pose in space.
static V guideShift[2*L];
static double along420[2*L];
static void weave420(int row,double gain,int init){
 V total={0},delta={0};
 int r=row%L/57,lo=r>1?114:r*57,hi=r<39?114:(40-r)*57;
 for(int c=1;c<57;c++){
  int i=row+c;
  V t=unit(sub(q[i+hi],q[i-lo]));
  if(init)along420[i]=dot(sub(rest[i],rest[i-1]),unit(sub(rest[i+hi],rest[i-lo])));
  V a=sub(q[i],q[i-1]);
  double h=dot(a,t);
  V crosswise=add(a,t,-h);
  double target=along420[i];
  double l=width[i];
  V b=add(add((V){0},t,target),unit(crosswise),sqrt(max(0,l*l-target*target)));
  delta=add(delta,sub(b,a),gain);
  copy[c]=delta;
  total=add(total,delta,1);
 }
 total=lerp416(add((V){0},total,1./57),copy[12],.47);
 for(int c=0;c<57;c++)guideShift[row+c]=sub(copy[c],total);
}

// Smooth the shear displacement along both walls before applying it.
// A single material station can sit directly on a sharp contact.
static void smooth420(void){
 for(int i=0;i<2*L;i++){
  int r=i%L/57;
  int a=i-(r<4?r:4)*57,b=i+(r>36?40-r:4)*57;
  V shift=add(guideShift[i],add(guideShift[a],guideShift[b],1),.9);
  V other=guideShift[i<L?i+L:i-L];
  q[i]=add(q[i],lerp416(add((V){0},shift,1/2.8),other,.25),1);
 }
}

// Turn the corner around the diagonal of the tapered free span.
// Roll both walls about a single neutral surface so a fold can travel
// through the binding without separating the sewn edges.
static void curl420(void){
 V end=q[L-1];
 V a=q[L-1-24],b=lerp416(q[L-1-13*57],q[2*L-1-13*57],.5);
 V hinge=unit(sub(b,a)),v=sub(end,a);
 V d=add(v,hinge,-dot(v,hinge));
 double reach=len(d);
 if(reach<.04)return;
 d=unit(d);
 V side=cross(hinge,d);
 double turn=angle(dot(tip420,side),max(.18,dot(tip420,d)));
#ifdef FREE_HEM_422
 double k=(1.03+.56*loose420)*min(1.03,max(-1.03,turn))/reach;
#else
 double k=(.64+.68*loose420)*min(.92,max(-.92,turn))/reach;
#endif
 if(abs(k)<.001)return;
 for(int f=0;f<2;f++)for(int r=14;r<=40;r++)for(int c=12;c<57;c++){
  int i=f*L+r*57+c;
  V delta=sub(q[i],a);
  double u=dot(delta,d),z=dot(delta,side);
  if(u<=0)continue;
  double w=smooth(14,24,r)*smooth(12,30,c);
  double s=min(u,reach),theta=k*s;
  double sn=sine(theta),cs=cosine(theta);
  double dy=(1/k-z)*sn-s+(u-s)*(cs-1);
  double dz=(1/k-z)*(1-cs)+(u-s)*sn;
  q[i]=add(add(q[i],d,w*dy),side,w*dz);
 }
}
