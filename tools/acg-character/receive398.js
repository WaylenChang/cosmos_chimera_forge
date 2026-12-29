    if(data.kind==='fold'){
     const n=data.args[0];
     fold398[0].set(values.subarray(0,3*n));
     fold398[2].set(values.subarray(3*n,6*n));
     engine398.fold(...data.args);
     values.set(fold398[0]);
    }else if(data.kind==='wall'){
     wall398.set(values.subarray(0,wall398.length));
     engine398.interior398(...data.args);
     values.set(wall398);
    }else{
     buf.set(data.refresh?values:values.subarray(0,3*2337));
     k.panel369(1,mode);
     values.set(buf.subarray(0,3*2337));
    }
