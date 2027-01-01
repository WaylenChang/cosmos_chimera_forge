if(location.hash.startsWith('#animation-lab'))setTimeout(()=>{
 const m=JSON.parse(localStorage.getItem('cosmos.animationLab.v3')||'{}');
 document.title='雨森 C150 · AG-03 · 影片 '+Object.keys(m?.videos||{}).length+' · 骨架 '+Object.keys(m?.skeletons||{}).length;
},7000);
