#include "drape425.h"

// Recover the loft of the cut around the moving midline. Leave the
// supported crown and both sewn edges to the attachment/contact pass.
static void loft426(void){
 for(int r=9;r<40;r++)for(int c=17;c<57;c++){
  int i=r*57+c;
  V d=sub(q[i],q[i+L]);
  double l=len(d),cut=len(sub(rest[i],rest[i+L]));
  double w=smooth(16,32,c)*smooth(8,20,r);
  double shift=.39*w*max(-.048,min(.048,cut-l))/max(.015,l);
  q[i]=add(q[i],d,shift);
  q[i+L]=add(q[i+L],d,-shift);
 }
}


// A cell's area is warp length times the perpendicular weft component.
// Rebuild that component in the current tangent plane. Limit the response
// of compressed cells so a fold cannot expand an entire neighbouring row.
static void area426(int row){
 int r=(row%L)/57,lo=r>0?57:0,hi=r<40?57:0;
 V sum={0},shift={0};
 double gain=.48*smooth(3,16,r);
 for(int c=1;c<57;c++){
  int i=row+c;
  V d=sub(q[i+hi],q[i-lo]),a=sub(q[i],q[i-1]);
  double l=max(1.e-7,len(d));
  V t=add((V){0},d,1/l);
  double cut=along420[i],h=dot(a,t);
  V tangent=add(a,t,-h);
  double across=sqrt(max(0,width[i]*width[i]-cut*cut));
  double ratio=(span[i+hi]-span[i-lo])/l;
  V goal=add(add((V){0},t,cut),unit(tangent),across*min(1.22,max(.92,ratio)));
  shift=add(shift,sub(goal,a),gain);
  copy[c]=shift;
  sum=add(sum,shift,1);
 }
 sum=lerp416(add((V){0},sum,1./57),copy[12],.56);
 for(int c=0;c<57;c++)guideShift[row+c]=sub(copy[c],lerp416(copy[0],sum,smooth(0,16,c)));
}

// Use an alternating relaxation on each material direction. Keep the
// contact pass last so a stretch correction cannot bypass the capsule.
static void tailor426(void){
 loft426();
 for(int f=0;f<2;f++){
  for(int r=1;r<40;r++)for(int c=1;c<=56;c++){
   int i=f*L+r*57+c;
   double t=height[i]/max(1e-8,height[i]+height[i+57]);
   V mid=lerp416(q[i-57],q[i+57],t);
   q[i]=lerp416(q[i],mid,.32);
  }
 }
 for(int row=0;row<2*L;row+=57)area426(row);
 smooth420();
 for(int row=0;row<2*L;row+=57)strip(row,0,57,1.12,.62);
}

// Redistribute a stretched column around its supported section. Correct
// the two sides relative to their common chord and keep the hem closed.
static void path426(void){
 double strain[2][57];
 for(int c=0;c<57;c++){
  int end=L-57+c;

  for(int f=0;f<2;f++){
   double l=0;
   for(int i=f*L+c+57;i<=end+f*L;i+=57)l+=len(sub(q[i],q[i-57]));
   strain[f][c]=max(-.22,min(.16,span[end+f*L]/max(.001,l)-1));
  }
 }
 for(int c=0;c<57;c++){
  int end=L-57+c;
  double err[2];
  for(int f=0;f<2;f++)err[f]=.5*strain[f][c]+.25*(strain[f][c<2?0:c-2]+strain[f][c>54?56:c+2]);
  double mean=.5*(err[0]+err[1]);
  V a=q[c],b=q[end];
  for(int f=0;f<2;f++)for(int i=c+f*L+57;i<=end+f*L;i+=57){
   double t=span[i]/span[end+f*L];
   V delta=add(add((V){0},sub(q[i],a),mean),sub(q[i],lerp416(a,b,t)),1.75*(err[f]-mean));
   double weight=.85*smooth(0,10,c)+.86*(1-smooth(0,10,c))*smooth(.36,.68,t);
   q[i]=add(q[i],delta,weight);
  }
 }

 // At the sewn return, propagate the available length from the last pin.
 for(int f=0;f<2;f++)for(int c=0;c<17;c++){
  int a=f*L+c+15*57;
  double w=1-smooth(1,17,c);
  V shift={0};
  for(int i=a+57;i<=a+25*57;i+=57){
   V d=sub(q[i],q[i-57]);
   shift=add(shift,d,min(.3,height[i]/max(.0001,len(d))-1));
   guideShift[i]=shift;
  }
  for(int i=a+57;i<=a+25*57;i+=57)q[i]=add(q[i],guideShift[i],.93*w);
 }
 for(int row=0;row<2*L;row+=57)strip(row,0,57,1.14,.65);

}

// Keep the original solution near either arm. Use the broad phase pad
// around each segment so a free section can still move behind a bent arm.
static double clearance426(V p,int k){
 V d=sub(joints[k+1],joints[k]),v=sub(p,joints[k]);
 double t=max(0,min(1,dot(v,d)/max(1e-9,dot(d,d))));
 return len(add(v,d,-t))-(k?.055:.074);
}

// Project the measured path residual after the loft and area correction.
// The length gradient at a node is the difference of its incident unit
// tangents. Use one terminal degree of freedom for both walls.
static double mobile426[2*L];
static void arc426(void){
 for(int c=0;c<57;c++){
  double err[2],den[2];
  V tip[2];
  for(int f=0;f<2;f++){
   int a=f*L+c,b=a+L-57;
   V last={0};
   double sum=0,norm=0;
   for(int i=a+57;i<=b;i+=57){
    V d=sub(q[i],q[i-57]);
    double l=max(1e-9,len(d));
    V t=add((V){0},d,1/l);
    if(i>a+57){
     V g=sub(last,t);
     guideShift[i-57]=g;
     norm+=mobile426[i-57]*dot(g,g);
    }
    last=t;
    sum+=l;
   }
   err[f]=span[b]-sum;
   den[f]=norm;
   tip[f]=last;
  }
  int end=L-57+c;
  V mean=unit(add(tip[0],tip[1],1));
  double slide=mobile426[end]*max(-.014,min(.014,.46*(err[0]+err[1])));
  for(int f=0;f<2;f++){
   int a=f*L+c,b=a+L-57;
   double residual=err[f]-slide*dot(tip[f],mean);
   double amount=max(-.0035,min(.0016,.75*residual/max(.01,den[f])));
   for(int i=a+57;i<b;i+=57){
    double u=(double)(i-a)/(L-57);
    V shift=add((V){0},guideShift[i],amount);
    guideShift[i]=add(shift,mean,slide*smooth(.45,1,u));
   }
   guideShift[b]=add((V){0},mean,slide);
  }
 }
 for(int i=0;i<2*L;i++)if(i%L>=57){
  int c=i%57;
  V d=guideShift[i];
  if(c&&c<56)d=lerp416(d,lerp416(guideShift[i-1],guideShift[i+1],.5),.48);
  q[i]=add(q[i],d,mobile426[i]);
 }
}
// Limit displacement from the solved drape without feeding the fit back.
static void finish426(void){
 static V solved[2*L];
 for(int i=0;i<2*L;i++)solved[i]=q[i];
 tailor426();
 path426();
 for(int i=0;i<2*L;i++){
  int r=i%L/57;
  V d=sub(q[i],solved[i]);
  double limit=.005+.029*smooth(5,27,r);
  double away=min(clearance426(solved[i],0),clearance426(solved[i],1));
  double w=smooth(0,.055,away)*limit/sqrt(limit*limit+dot(d,d));
  q[i]=add(solved[i],d,w);
  mobile426[i]=smooth(0,.028,away)*smooth(0,4,r)*(1-(1-smooth(0,4,i%57))*(1-smooth(15,19,r)));
 }
 // The two walls must have one actual endpoint before evaluating
 // either residual, otherwise closing the seam changes both lengths.
 seam416();
 pin423();
 arc426();
 arc426();
}
