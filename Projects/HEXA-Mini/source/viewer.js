function createProject({T, $, data, host, scene, camera, display, orbit}) {
  let target,extent;
  const geo={};
  const sceneRoot=new T.Group();
  scene.add(sceneRoot);
  const highlight=new T.LineBasicMaterial({color:0x203b39});

  const outlines={};
  function perimeter(o){
   const g=o.geometry;
   if(!outlines[g.uuid]){
    // Top indices, bottom, then one triangle per consecutive top rim point.
    const a=g.index.array;
    let j=g.groups[0].count,n=0;
    while(j<a.length&&a[j]!==0)j+=3;
    while(j<a.length&&a[j]===n){n++;j+=3}
    const outline=new T.BufferGeometry();
    outline.setAttribute('position',g.attributes.position);
    outline.setDrawRange(0,n);outlines[g.uuid]=outline
   }
   const rim=new T.LineLoop(outlines[g.uuid],highlight);
   rim.position.z=.09;
   return rim
  }
  function unpack(s,kind){return new kind(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer)}
  function model(k,base,accent){
   const id=[k,base,accent].join('/');
   if(geo[id])return geo[id];
   const [v,f,n]=data.meshes[k],xyz=Float32Array.from(unpack(v,Int32Array),x=>x*.01),tri=unpack(f,Uint16Array);
   const tint=new T.Color(),g=new T.BufferGeometry(),col=new Float32Array(xyz.length),a=new T.Color(data.colors[base]),b=new T.Color(data.colors[accent]||data.colors[base]);
   g.setAttribute('position',new T.BufferAttribute(xyz,3));
   for(let j=0;j<xyz.length;j+=3){
    const z=xyz[j+2],mix=accent?Math.min(1,Math.max(0,(z-9)/.4)):0;
    tint.copy(a).lerp(b,mix).toArray(col,j)
   }
   g.setAttribute('color',new T.BufferAttribute(col,3));
   g.setIndex(new T.BufferAttribute(n?tri.slice(0,n*3):tri,1));g.computeVertexNormals();
   g.setIndex(new T.BufferAttribute(tri,1));g.addGroup(0,n*3,0);g.addGroup(n*3,tri.length-n*3,1);
   return geo[id]=g
  }
  const shared=[false,true].map(flatShading=>new T.MeshPhongMaterial({vertexColors:true,flatShading,shininess:12,specular:0x151515}));
  const marker=new T.MeshBasicMaterial({color:0x125e54,side:T.DoubleSide}),chalk=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide});
  const circle=new T.CircleGeometry(1,32),bar=new T.PlaneGeometry(1.05,.17);
  let rows=[],selected=0,raised=true,historyList=[],toHit=[],lifted,preset;
  const pitch=()=>data.pitch;
  const centre=([q,r])=>[pitch()*(q+r/2),pitch()*r*Math.sqrt(3)/2];
  function id([q,r]){return q+','+r}
  function next([q,r],i){const [s,t]=data.steps[(i+6)%6];return [q+s,r+t]}
  function mesh(k,col,accent){return new T.Mesh(model(k,col,accent),shared)}
  function place(o,row,i){
   const [x,y]=centre(row);o.position.set(x,y,0);o.rotation.z=i*Math.PI/3;sceneRoot.add(o);
  }
  function options(control,list){
   control.replaceChildren(...list.map(s=>new Option(s.replace(/(\d+)([AB]?)$/,' $1° $2').replace(/([a-z])([AB])$/,'$1 $2'),s)))
  }
  function render(fit=false){
   sceneRoot.clear();toHit=[];
   const field=new Map(rows.map(t=>[id(t),t])),spots=new Map();

   rows.forEach((row,index)=>{
    const [q,r,k,t]=row,group=new T.Group();
     const col=['Sea','Apricot','Deep'][((q-r)%3+3)%3],ink=col==='Apricot'?'Deep':'Maple';
     if(raised)group.add(mesh(k,col,ink));
     else group.add(mesh('Blank',col),mesh(k+'Ink',ink))
    group.children.forEach(o=>{o.userData={index};toHit.push(o)});
    place(group,row,2*t);
    if(index===selected){lifted=group;group.add(perimeter(group.children[0]))}
    for(let i=0;i<6;i++){
     const cell=next(row,i),other=field.get(id(cell));
     if(other)continue;
     spots.set(id(cell),cell);

    }
   });
   const active=rows[selected];
   $('shape').value=active[2];
   $('pick').replaceChildren(...rows.map(([q,r,k],i)=>new Option((i+1)+' · '+k+' ('+q+', '+r+')',i)));
   $('pick').value=selected;
   $('summary').textContent='Tile '+(selected+1)+' of '+rows.length+' · '+active[3]*120+'°';
   $('undo').disabled=!historyList.length;$('remove').disabled=rows.length===1;
   $('flat').setAttribute('aria-pressed',!raised);$('raised').setAttribute('aria-pressed',raised);
   const connected=new Set([id(rows[0])]);
   connected.forEach(k=>{for(let i=0;i<6;i++){const n=id(next(field.get(k),i));if(field.has(n))connected.add(n)}});
   const warnings=[];
   if(connected.size<rows.length)warnings.push('Separate groups');
   $('status').classList.toggle('issue',!!warnings.length);
   $('status').textContent=rows.length+' tiles'+' · '+(raised?'Raised lines':'Engraved or painted')+' · '+(warnings.length?warnings.join(' · '):'Aligned');
   $('caption').textContent='Turn any tile by 120° to change where its lines lead.';
   if($('add').checked)for(const cell of spots.values()){
    const m=new T.Mesh(circle,marker);
    m.userData={cell};place(m,cell,0);m.scale.setScalar(pitch()*(.13));m.position.z=4;
    for(const a of [0,Math.PI/2]){
     const l=new T.Mesh(bar,chalk);l.position.z=.04;l.rotation.z=a;m.add(l)
    }
    toHit.push(m)
   }
   if(fit)frame();lift()
  }
  function lift(){
   const h=+$('lift').value*(.24);
   lifted.position.z=h;
   $('liftValue').textContent=h.toFixed(1)+' mm';draw()
  }
  function frame(){
   orbit.zoom=1;display.resetPan();orbit.pitch=1.23;orbit.yaw=.22;
   const b=new T.Box3().setFromObject(sceneRoot),size=b.getSize(new T.Vector3());
   target=b.getCenter(new T.Vector3());
   extent=[size.x*1.08+size.y*.14,size.y*(.99)+size.x*.16+size.z*.36];draw()
  }
  function restore(){
   preset=$('layout').value;
   rows=structuredClone(data.presets[preset]);
   historyList=[];selected=Math.max(0,rows.findIndex(([q,r])=>!q&&!r));$('lift').value=0;
   render(true)
  }
  function save(){historyList.push([structuredClone(rows),selected]);if(historyList.length>60)historyList.shift();$('lift').value=0}
  $('undo').onclick=()=>{if(historyList.length){[rows,selected]=historyList.pop();$('lift').value=0;render(true)}};
  $('rotate').onclick=()=>{save();rows[selected][3]=(rows[selected][3]+1)%3;render()};
  $('apply').onclick=()=>{save();rows[selected][2]=$('shape').value;render()};
  $('remove').onclick=()=>{if(rows.length>1){save();rows.splice(selected,1);selected=Math.min(selected,rows.length-1);render(true)}};
  $('pick').onchange=()=>{selected=+$('pick').value;$('lift').value=0;render()};
  $('lift').oninput=lift;
  $('add').onchange=()=>render(true);

  $('flat').onclick=()=>{raised=false;render()};
  $('raised').onclick=()=>{raised=true;render()};
  $('layout').onchange=restore;$('reload').onclick=restore;
  $('export').onclick=()=>{
   const items=[...rows.map(([q,r,k,t])=>[q,r,k,120*t])];
   const csv=['Set,Surface,q,r,Part,Turn CCW degrees,Centre X mm,Centre Y mm',...items.map(row=>['Mini',raised?'Raised':'Flat',...row,...centre(row).map(x=>x.toFixed(3))].join(','))].join('\r\n');
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='HEXA-Mini.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
  };

  function tap(e){
   const box=host.getBoundingClientRect(),ray=new T.Raycaster();
   ray.setFromCamera({x:2*(e.clientX-box.left)/box.width-1,y:1-2*(e.clientY-box.top)/box.height},display.camera);
   const found=ray.intersectObjects(toHit,false)[0];if(!found)return;
   const {cell,index}=found.object.userData;
   if(cell){save();selected=rows.length;rows.push([...cell,$('shape').value,0]);render(true)}
   else{selected=index;$('lift').value=0;render()}
  }
  function draw() {
    display.frame(target,extent);
  }

  return {draw, reset: frame, start() {
    options($('layout'),Object.keys(data.presets));
    options($('shape'),data.motifs);
    $('layout').value='Weave';
    restore();
  }, actions: {tap}};
}
