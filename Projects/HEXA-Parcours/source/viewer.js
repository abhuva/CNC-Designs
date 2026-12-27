function createProject({T, $, data, host, scene, camera, display, orbit}) {
  let target,extent;
  const geo={};
  const sceneRoot=new T.Group();
  scene.add(sceneRoot);
  const highlight=new T.LineBasicMaterial({color:0x203b39});
  const warning=new T.MeshBasicMaterial({color:0xdd3f15,side:T.DoubleSide});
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
   rim.position.z=.65;
   return rim
  }
  function unpack(s,kind){return new kind(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer)}
  function model(k,base,accent){
   const id=[k,base,accent].join('/');
   if(geo[id])return geo[id];
   const [v,f,n,wide]=data.meshes[k],xyz=Float32Array.from(unpack(v,Int32Array),x=>x*.01),tri=unpack(f,wide?Uint32Array:Uint16Array);
   const tint=new T.Color(),g=new T.BufferGeometry(),col=new Float32Array(xyz.length),a=new T.Color(data.colors[base]),b=new T.Color(data.colors[accent]||data.colors[base]);
   g.setAttribute('position',new T.BufferAttribute(xyz,3));
   for(let j=0;j<xyz.length;j+=3){
    const z=xyz[j+2],mix=accent?Math.min(1,Math.max(0,(z-30)/2)):0;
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
  let rows=[],selected=0,historyList=[],toHit=[],trims=[],lifted,preset;
  const pitch=()=>data.pitch;
  const centre=([q,r])=>[pitch()*(q+r/2),pitch()*r*Math.sqrt(3)/2];
  function id([q,r]){return q+','+r}
  function next([q,r],i){const [s,t]=data.steps[(i+6)%6];return [q+s,r+t]}
  function end(row,i){return row?data.ports[row[2]][(i+6-2*row[3])%6]||0:0}
  function mesh(k,col,accent){return new T.Mesh(model(k,col,accent),shared)}
  function place(o,row,i){
   const [x,y]=centre(row);o.position.set(x,y,0);o.rotation.z=i*Math.PI/3;sceneRoot.add(o);
  }
  function options(control,list){
   control.replaceChildren(...list.map(s=>new Option(s.replace(/(\d+)([AB]?)$/,' $1° $2').replace(/([a-z])([AB])$/,'$1 $2'),s)))
  }
  function render(fit=false){
   sceneRoot.clear();toHit=[];trims=[];
   const field=new Map(rows.map(t=>[id(t),t])),spots=new Map();
   let faults=0;
   rows.forEach((row,index)=>{
    const [q,r,k,t]=row,group=new T.Group();
    const path=Object.keys(data.ports[k]).length>0;
    group.add(mesh(k,path?'Maple':['Ridges','Rock'].includes(k)?'Honey':'Birch',path?'Sea':null))
    group.children.forEach(o=>{o.userData={index};toHit.push(o)});
    place(group,row,2*t);
    if(index===selected){lifted=group;group.add(perimeter(group.children[0]))}
    for(let i=0;i<6;i++){
     const cell=next(row,i),other=field.get(id(cell));
     if((!other||i<3)&&end(row,i)!==end(other,i+3)){
      faults++;
      const dot=new T.Mesh(circle,warning);
      const [x,y]=centre(row),[u,v]=centre(cell);
      dot.position.set((x+u)/2,(y+v)/2,96);dot.scale.setScalar(19);sceneRoot.add(dot)
     }
     if(other)continue;
     spots.set(id(cell),cell);
     if($('trim').checked){
      const corner=j=>field.has(id(next(row,j)))?'I':'O';
      const name=(i%2?'Socket-':'Tab-')+corner(i-1)+corner(i+1);
      place(mesh(name,'Honey'),row,i);trims.push([q,r,name,i*60])
     }
    }
   });
   const active=rows[selected];
   $('shape').value=active[2];
   $('pick').replaceChildren(...rows.map(([q,r,k],i)=>new Option((i+1)+' · '+k+' ('+q+', '+r+')',i)));
   $('pick').value=selected;
   $('summary').textContent='Tile '+(selected+1)+' of '+rows.length+' · '+active[3]*120+'°';
   $('undo').disabled=!historyList.length;$('remove').disabled=rows.length===1;
   const connected=new Set([id(rows[0])]);
   connected.forEach(k=>{for(let i=0;i<6;i++){const n=id(next(field.get(k),i));if(field.has(n))connected.add(n)}});
   const warnings=[];
   if(faults)warnings.push(faults+' unmatched path '+(faults===1?'end':'ends'));
   if(connected.size<rows.length)warnings.push('Separate groups');
   if(!$('trim').checked)warnings.push('Exposed joints');
   $('status').classList.toggle('issue',!!warnings.length);
   $('status').textContent=rows.length+' tiles'+' · '+trims.length+' edge pieces'+' · '+(warnings.length?warnings.join(' · '):'Heights match');
   $('caption').textContent='A flat exit sits at 30 mm. Paths meet at 60 or 90 mm. Add a matching entry at an open end.';
   if($('add').checked)for(const cell of spots.values()){
    const m=new T.Mesh(circle,marker);
    m.userData={cell};place(m,cell,0);m.scale.setScalar(pitch()*(.10));m.position.z=25;
    for(const a of [0,Math.PI/2]){
     const l=new T.Mesh(bar,chalk);l.position.z=.04;l.rotation.z=a;m.add(l)
    }
    toHit.push(m)
   }
   if(fit)frame();lift()
  }
  function lift(){
   const h=+$('lift').value*(1.55);
   lifted.position.z=h;
   $('liftValue').textContent=h.toFixed(1)+' mm';draw()
  }
  let sample;
  const patches = new Map();
  function patch(name){
   if(!patches.has(name)){
    const {size,count,z}=data.samples[name], heights=unpack(z,Uint16Array);
    const surface=new T.PlaneGeometry(size,size,count,count);
    const p=surface.attributes.position;
    // PlaneGeometry starts at +Y. The machining grid starts at -Y.
    for(let i=0;i<p.count;i++){
     const j=i%(count+1),r=Math.floor(i/(count+1));
     p.setZ(i,heights[(count-r)*(count+1)+j]/100);
    }
    surface.computeVertexNormals();
    const material=new T.MeshPhongMaterial({color:data.colors.Birch,side:T.DoubleSide,shininess:8});
    const block=new T.Mesh(surface,material);
    // Side triangles have separate normals to keep a crisp edge on the sample.
    const sides=[], stride=count+1, last=count*stride;
    function wall(i,j){
     const x=p.getX(i),y=p.getY(i),u=p.getX(j),v=p.getY(j);
     sides.push(x,y,p.getZ(i), x,y,0, u,v,p.getZ(j), x,y,0, u,v,0, u,v,p.getZ(j))
    }
    for(let i=0;i<count;i++){
     wall(last+i,last+i+1);
     wall(count+(i+1)*stride,count+i*stride);
     wall(i+1,i);
     wall(i*stride,(i+1)*stride);
    }
    const walls=new T.BufferGeometry();
    walls.setAttribute('position',new T.Float32BufferAttribute(sides,3));
    walls.computeVertexNormals();
    block.add(new T.Mesh(walls,material));
    const bottom=new T.Mesh(new T.PlaneGeometry(size,size),material);
    bottom.rotation.x=Math.PI;
    block.add(bottom);
    patches.set(name,block)
   }
   return patches.get(name)
  }
  function inspect(key){
   const name=Object.hasOwn(data.samples,key)?key:'Course';
   if(sample)scene.remove(sample);
   sample=name==='Course'?null:patch(name);
   sceneRoot.visible=!sample;
   $('tap').hidden=$('editor').hidden=!!sample;
   $('detail').hidden=!sample;
   document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===name));
   if(sample){
    scene.add(sample);
    $('description').textContent={
     Rock:'Follow the fracture across two broad, broken shelves of stone.',
     Pebbles:'Large rounded stones sit above smaller ones that fill the gaps.',
     Sand:'The smallest changes in height come from individual grains and clusters.'
    }[name];
    $('map').href='Heightmaps/'+name+'.png';
    $('cut').href='Samples/'+name+'.stl';
    $('solid').href='Trail/'+name+'.stl';
    $('crop').src=$('photo').href=name+'.png';
    $('crop').alt=name+' relief in wood';
   }

   frame()
  }
  document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{
   inspect(b.dataset.view);
   history.replaceState(null,'','#'+b.dataset.view);
   if(matchMedia('(max-width:900px)').matches)window.scrollTo(0,0)
  });
  window.addEventListener('hashchange',()=>inspect(location.hash.slice(1)));
  function frame(){
   orbit.zoom=1;display.resetPan();orbit.pitch=sample ? .76 : .86;orbit.yaw=.22;
   const b=new T.Box3().setFromObject(sample || sceneRoot),size=b.getSize(new T.Vector3());
   target=b.getCenter(new T.Vector3());
   extent=[size.x*1.08+size.y*.14,size.y*(.89)+size.x*.16+size.z*.36];draw()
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
  $('trim').onchange=()=>render(true);
  $('layout').onchange=restore;$('reload').onclick=restore;
  $('export').onclick=()=>{
   const items=[...rows.map(([q,r,k,t])=>[q,r,k,120*t]),...trims];
   const csv=['Set,Surface,q,r,Part,Turn CCW degrees,Centre X mm,Centre Y mm',...items.map(row=>['Parcours','Relief',...row,...centre(row).map(x=>x.toFixed(3))].join(','))].join('\r\n');
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='HEXA-Parcours.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
  };

  function tap(e){
   if(sample)return;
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
    options($('shape'),Object.keys(data.ports));
    restore();
    inspect(location.hash.slice(1));
  }, actions: {tap}};
}
