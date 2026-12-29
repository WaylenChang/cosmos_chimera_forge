     face[i].lerp(point161,1-released);
     if(barrier185&&released>0){
      const normal185=mid161.subVectors(point161,base161);
      normal185.addScaledVector(forward161,-normal185.dot(forward161)).normalize();
      const distance=axis160.subVectors(face[i],base161).dot(normal185);
      const bound=radius*barrier185;
      if(distance<bound)face[i].addScaledVector(normal185,bound-distance);
     }
