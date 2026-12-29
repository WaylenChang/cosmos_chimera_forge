// Original room controls remain authoritative for motion selection.
 const combat794=COMBAT794;
 const paired794=PAIRED794, shield794=SHIELD794;
 const query794=new URLSearchParams(location.search);
 const names794={twin:'雙刃',sword:'單手劍',dagger:'匕首',axe:'手斧',wand:'短杖',hammer:'錘',mace:'釘錘'};
 function picker794(id,label,options){
   const box=document.createElement('select');
   box.id='combat794-'+id;
   box.setAttribute('aria-label',label);
   box.style.cssText='width:100%;min-width:0';
   for(const item of options)box.add(new Option(label+' · '+names794[item],item));
   if(options.includes(query794.get(id)))box.value=query794.get(id);
   return box;
 }
 const right794=picker794('right','右手',Object.keys(paired794));
 const left794=picker794('left','左手',Object.keys(paired794));
 const main794=picker794('main','盾搭配',['sword',...Object.keys(shield794)]);
 const strip794=document.createElement('div');
 strip794.style.cssText='display:grid;gap:5px;grid-template-columns:repeat(2,minmax(0,1fr));min-width:0;width:100%;margin:10px 0 12px';
 const action794=document.createElement('select');
 action794.id='combat794-actions';
 action794.style.cssText='grid-column:1/-1;min-width:0;width:100%';
 action794.setAttribute('aria-label','雨森 794 武器動作');
 action794.add(new Option('武器動作',''));
 for(const [type,label] of Object.entries({heavy:'雙手武器',dual:'雙持',shield:'單手與盾',mobile:'射擊及投擲'})){
    const group=document.createElement('optgroup');group.label=label;
    for(const [key,row] of Object.entries(combat794)){
      if(row.family!==type)continue;
      group.append(new Option(row.label,key));
    }
    action794.append(group);
 }
 action794.onchange=()=>{
   const item=[...asset.actualClips].find(([,c])=>c.name===action794.value);
   if(!item)return;
   const control=$('clipSelect');
   control.value=item[0];control.dispatchEvent(new Event('change',{bubbles:true}));
 };
 const heading794=document.createElement('h3');
 heading794.style.cssText='grid-column:1/-1;margin:0';
 heading794.textContent='武器動作';
 strip794.append(heading794,action794,right794,left794,main794);
 main794.style.gridColumn='1/-1';
 for(const picker of [action794,left794,right794,main794]){
   picker.style.cssText+=';height:33px;padding:0 6px;font:14px system-ui;background:#203946;color:#eef6f2;border:1px solid #42616d;border-radius:7px';
 }
 const aim794=document.createElement('label'),show794=document.createElement('input');
 show794.type='checkbox';show794.checked=query794.get('target')==='1';
 show794.id='combat794-target';
 aim794.style.cssText='grid-column:1/-1;display:flex;align-items:center;gap:5px;font-size:12px;color:#bdd8d7';
 aim794.append(show794,document.createTextNode('顯示正前方與地面距離'));
 strip794.append(aim794);
 function guide794(v){
   if(!v?.clone)return;
   const visible=!!combat794[v.clip?.name]&&show794.checked;
   if(!v.forward794&&visible){
     // The actor root is fixed. Hip translation, step length and turns remain measurable.
     const pts=[0,.003,0,0,.003,2,-.06,.003,1.92,0,.003,2,.06,.003,1.92,0,.003,2];
     for(const d of [.5,1,1.5,2])pts.push(-.12,.003,d,.12,.003,d);
     for(const x of [-.18,.18])pts.push(x,.003,.5,x,.003,2);
     const g=new THREE.BufferGeometry();
     g.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
     const guide=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:0x146a76}));
     guide.name='Forward794';guide.userData.prop431=true;
     v.clone.add(guide);v.forward794=guide;
   }
   if(v.forward794)v.forward794.visible=visible;
 }
 show794.onchange=()=>views.forEach(guide794);
 function update794(v){
   guide794(v);
   if(v!==views[0])return;
   const k=v?.clip?.name, row=combat794[k];
   const active=asset?.model?.userData?.rainProfile==='amemori_sumiha';
   if(strip794.dataset.clip===k&&strip794.dataset.enabled===String(active))return;
   strip794.dataset.clip=k;strip794.dataset.enabled=String(active);
   strip794.style.display=active?'grid':'none';
   right794.style.display=left794.style.display=row?.family==='dual'?'':'none';
   main794.style.display=[548,560,587].includes(row?.camera)?'':'none';
   action794.value=row?k:'';
 }
 for(const box of [right794,left794,main794]){
   box.onchange=()=>{
     for(const v of views){
       const row=combat794[v.clip?.name];
       if(!row)continue;
       const apply=({613:apply613,548:apply548,560:apply560,587:apply587})[row.camera];
       if(apply){clearGrip(v);apply(v)}
     }
   };
 }
