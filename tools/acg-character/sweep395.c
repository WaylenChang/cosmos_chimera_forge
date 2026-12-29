  // Residuals vary with delta, denominators only with the projected fields.
  // Keep the global sum in row order and each yarn sum in increasing index order.
  double length395[W],width395[H],sum395=1e-12,areaError395=.35*area;
  for(int c=0;c<W;c++)length395[c]=1e-12;
  for(int r=1;r<H-1;r++){
   double w=1e-12;
   for(int c=0;c<W;c++){
    int i=r*W+c;
    areaError395-=dot(grad[i],delta[i]);
    sum395+=dot(grad[i],grad[i]);
    w+=dot(weft182[i],weft182[i]);
    length395[c]+=dot(warp182[i],warp182[i]);
   }
   width395[r]=w;
  }
  for(int sweep=0;sweep<3;sweep++){
   double lift=clamp(areaError395/sum395,-.05,.05)*.9;
   double residual[W],step[W];
   for(int c=0;c<W;c++)residual[c]=col182[c];
   for(int r=1;r<H-1;r++){
    double err=.14*row182[r];
    for(int c=0;c<W;c++){
     int i=r*W+c;
     delta[i]=add(delta[i],scale(grad[i],lift));
     err-=dot(weft182[i],delta[i]);
    }
    double h=clamp(err/width395[r],-.05,.05)*.85;
    for(int c=0;c<W;c++){
     int i=r*W+c;
     delta[i]=add(delta[i],scale(weft182[i],h));
     residual[c]-=dot(warp182[i],delta[i]);
    }
   }
   for(int c=0;c<W;c++){
    double e=residual[c];
    step[c]=(c<tape||e<=0)?clamp(e/length395[c],-.05,.05):clamp(e/work[c],0,.05);
   }
   areaError395=.35*area;
   for(int r=1;r<H-1;r++)for(int c=0;c<W;c++){
    int i=r*W+c;
    V dir=(c<tape||residual[c]<=0)?warp182[i]:tmp[i];
    delta[i]=add(delta[i],scale(dir,step[c]));
    if(sweep<2)areaError395-=dot(grad[i],delta[i]);
   }
  }
