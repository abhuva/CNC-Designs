function createProject({T, $, data, scene, display, orbit}) {
  const p=data.params;
  const modes={
   lane:['One lane','Release the ball near either end and catch it on the opposite upslope.',-.45,.55,994,535,[0,0,85]],
   side:['Symmetric arc','At the stops the ball centre sits 58 mm above its lowest position. Its maximum travel along the horizontal is 748 mm.',0,0,988,255,[0,0,87]],
   pair:['Two lanes','Align both bases the same way. Six enclosed discs in one edge face the continuous steel strip on the next lane.',-.44,.87,1060,670,[0,0,85]],
   parts:['Tab joints','Each stop has two side tenons and one foot. The two rails have three feet each. All eight feet seat in the base.',-.38,.7,1100,685,[0,0,118]],
   apart:['Inside the joint','The disc goes into the blind pocket from the back. The carrier bonds to the core. The steel strip belongs to the neighbouring lane.',.61,.80,264,238,[366,24,6]]
  };

  let mode='lane',frame=null,objects=[],target,ballX=-350;
  const geo={},materials={};
  for(const [key,[verts,faces]] of Object.entries(data.meshes)){
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts.flat(),3));
   g.setIndex(faces.flat());g.computeVertexNormals();geo[key]=g
  }
  for(const [k,c] of Object.entries({Birch:0xe6b77c,Carrier:0xc58750,Steel:0x98aeb7,Magnet:0x475c69,Blue:0x1f76bd,Vermilion:0xe74820})){
   materials[k]=new T.MeshPhongMaterial({color:c,shininess:38,specular:['Birch','Carrier'].includes(k)?0x111111:0x666666})
  }
  function draw() {
    const v=modes[mode];
    display.frame(target,[v[4],v[5]],v[4]);
  }
  function position(){
   $('play').disabled=Math.abs(ballX)<1 && !pass;
   let t=+$('split').value/100;
   const lift=Math.min(1,t/.35),spread=Math.max(0,(t-.35)/.65);
   $('pc').textContent=Math.round(100*t)+'%';
   $('mm').textContent=Math.round(ballX)+' mm';
   for(const item of objects){
    const {mesh,key,origin}=item;
    mesh.position.copy(origin);
    if(key==='Ball'){
      const x=origin.y>0?-ballX:ballX;
      mesh.position.x=x;mesh.position.z=p.low+p.radius-Math.sqrt(p.orbit**2-x*x)
    }
    if(mode==='parts'){
      if(key==='Rail'){mesh.position.y+=Math.sign(origin.y)*spread*64;mesh.position.z+=lift*68}
      if(key==='Stop'){mesh.position.z+=lift*68}
      if(key==='Steel')mesh.position.y-=t*80;
      if(key==='Magnet')mesh.position.y+=t*37;
      if(key==='Carrier')mesh.position.y+=t*80;
    }
    if(mode==='apart'){
      if(key==='CarrierEnd')mesh.position.y=30*t;
      if(key==='SteelEnd')mesh.position.y=118+47*t;
      if(key==='Magnet')mesh.position.y=14*t;
    }
   }
   draw()
  }
  let pass=null;
  function pause(keep=false){cancelAnimationFrame(frame);frame=null;if(!keep)pass=null;$('play').textContent=keep?'Resume':'Play pass'}
  function move(x){ballX=x;$('pos').value=x;position()}
  function jump(x){pause();move(x)}
  $('play').onclick=()=>{
   if(frame!==null){pause(true);return}
   if(!pass)pass={initial:ballX,u:0};
   let start=performance.now()-2100*pass.u;
   $('play').textContent='Pause';
   // Smooth preview along the actual centre locus. End the pass on the upslope.
   function tick(now){
     let u=pass.u=Math.min((now-start)/2100,1),x=pass.initial*Math.cos(Math.PI*.83*u);
     move(x);
     if(u<1)frame=requestAnimationFrame(tick);else pause()
   }
   frame=requestAnimationFrame(tick)
  };
  $('left').onclick=()=>jump(-374);$('right').onclick=()=>jump(374);
  $('pos').oninput=e=>jump(+e.target.value);$('split').oninput=position;
  function choose(name){
   pause();mode=name;const v=modes[mode];orbit.yaw=v[2];orbit.pitch=v[3];orbit.zoom=1;display.resetPan();target=new T.Vector3(...v[6]);
   $('title').textContent=v[0];$('note').textContent=v[1];
   const detail=mode==='apart',exploded=detail||mode==='parts';
   $('roll').hidden=exploded;$('explode').hidden=!exploded;
   $('group').textContent=detail?'One magnetic edge':'One lane';
   $('bottom').textContent=detail?'Test the finished joint for holding force and retention before use.':'At the centre, the ball clears the base by 27.8 mm. Both running edges have an R1 roundover.';
   let rows=detail?[['Magnets','6 × Ø8 × 5'],['Pocket','Ø8.2 × 5.1'],['Carrier','900 × 12 × 6'],['Outer skin','0.9'],['Steel strip','900 × 12 × 1']]:[['Base','900 × 118'],['Stageball','Ø80'],['Inner gap','60'],['Rail radius','1260'],['Stop height','156']];
   $('dims').innerHTML=rows.map(([k,a])=>'<tr><th>'+k+'</th><td>'+a+'</td></tr>').join('');
   document.querySelectorAll('nav [data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));

   for(let o of objects)scene.remove(o.mesh);objects=[];
   const model=detail?'apart':mode==='pair'?'pair':'lane';
   for(const [n,key,mat,matrix] of data[model]){
     if(exploded&&key==='Ball')continue;
     const mesh=new T.Mesh(geo[key],materials[mat]);mesh.applyMatrix4(new T.Matrix4().set(...matrix.flat()));
     if(mat==="Birch"||mat==="Carrier")display.outline(mesh);
     scene.add(mesh);objects.push({key,mesh,origin:mesh.position.clone()})
   }
   $('split').value=100;position()
  }
  document.querySelectorAll('nav [data-mode]').forEach(b=>b.onclick=()=>choose(b.dataset.mode));

  return {draw, reset: ()=>{jump(-350);choose(mode)}, start() {
    choose('lane');
  }};
}
