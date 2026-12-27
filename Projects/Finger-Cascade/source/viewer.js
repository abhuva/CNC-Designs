function createProject({T, $, data, host, scene, camera, display, orbit}) {
  let mode='board',target,extent;
  const solids=[],geo={},materials={},groups=data.groups;
  for(const [key,[verts,faces]] of Object.entries(data.meshes)){
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts.flat(),3));
   g.setIndex(faces.flat());g.computeVertexNormals();geo[key]=g
  }
  for(const [k,color] of Object.entries(data.colors)){
   materials[k]=new T.MeshPhongMaterial({color,shininess:k==='Vermilion'?58:15,flatShading:k!=='Vermilion',specular:k==='Vermilion'?0x999999:0x111111})
  }
  function draw() {
    display.frame(target,extent);
  }

  const deck=new T.Group(),matrix=a=>new T.Matrix4().set(...a.flat());
  const level=matrix(data.tilt),inv=level.clone().invert();
  level.decompose(deck.position,deck.quaternion,deck.scale);scene.add(deck);
  materials.Glass=new T.MeshPhongMaterial({color:0xc2ecf6,transparent:true,opacity:.09,depthWrite:false});
  materials.Steel=new T.MeshPhongMaterial({color:0x9cadbd,specular:0xffffff,shininess:27});
  const balls=[],pads=[],springs=[],keys=[0,1].map(()=>{
   const g=new T.Group();g.position.set(0,...data.pivot);deck.add(g);return g
  });
  data.case.forEach(([name,k,c,pose],i)=>{
   const group=groups[i], isKey=['left','right'].includes(group);
   const o=new T.Mesh(geo[k],materials[k==='Cap'?'Rubber':c]);
   const m=inv.clone().multiply(matrix(pose));
   if(isKey)m.premultiply(new T.Matrix4().makeTranslation(0,-data.pivot[0],-data.pivot[1]));
   m.decompose(o.position,o.quaternion,o.scale);
   if(k==='Ball'){o.material=materials.Steel.clone();o.material.emissive.setHex(0x263344)}
   if(k==='Shield'){
    o.position.z+=.12;
    // The studio tool otherwise makes the clear cover cast a fully opaque shadow.
    Object.defineProperty(o,'castShadow',{get:()=>false,set:()=>{}});
    Object.defineProperty(o,'receiveShadow',{get:()=>false,set:()=>{}})
   }
   o.userData={k,group,home:o.position.clone()};
   o.name=name;
   (isKey?keys[+(group==='right')]:deck).add(o);solids.push(o);
   if(k==='Spring')springs.push(o);
   if(k==='Touch')pads.push(o);
   if(k==='Ball')balls.push(o)
  });
  const sides=[-1,1],path=data.path;
  function key(i,f){
   const a=T.MathUtils.degToRad(data.travel*f);
   keys[i].rotation.x=a;
   springs[i].scale.z=(36-24*Math.tan(a)-6/Math.cos(a))/30
  }
  function seat(b,i,t){
   const p=Math.min(135,Math.floor(4*t)),[x,y]=data.seat[p].map((v,j)=>T.MathUtils.lerp(v,data.seat[p+1][j],4*t-p));
   b.position.set(sides[i]*x,y,8)
  }
  function onRoute(b,i,d){
   const u=Math.min(path.length-1,d*(path.length-1)),p=Math.floor(u),q=Math.min(p+1,path.length-1);
   b.position.set(-sides[i]*T.MathUtils.lerp(path[p][0],path[q][0],u-p),T.MathUtils.lerp(path[p][1],path[q][1],u-p),8)
  }
  let waiting,air,age,halt,auto,clock,raf,beat,nextHand,elapsed;
  function counts(){
   $('lc').textContent='Left  '+waiting[0].length;
   $('rc').textContent=waiting[1].length+'  Right';
   $('flight').textContent=halt?'Contact':air.length?air.length+' rolling':'At rest';
   $('play').textContent=auto?'Stop demo':'Play demo';
   for(const id of ['left','right','both'])$(id).disabled=halt;
  }
  function rest(n=2){
   cancelAnimationFrame(raf);raf=0;air=[];waiting=[balls.slice(0,n),balls.slice(n)];
   age=[500,500];halt=auto=false;elapsed=beat=nextHand=0;
   waiting.forEach((list,i)=>{key(i,0);list.forEach((b,j)=>seat(b,i,data.queue[j]))});
   $('hint').textContent=n===3?'Tap left once and wait for the return.':'Start on the left. Alternate hands and keep a steady beat.';
   counts();draw()
  }
  function strike(i){
   if(halt||mode!=='board'||!waiting[i].length||age[i]<240)return;
   age[i]=0;air.push({b:waiting[i].shift(),i,t:0});
   $('hint').textContent='Keep alternating. Let each key return.';
   counts();wake()
  }
  function hit(i){auto=false;counts();strike(i)}
  function step(dt){
   elapsed+=dt;
   if(auto&&elapsed>=beat){strike(nextHand);nextHand=1-nextHand;beat+=540}
   for(let i=0;i<2;i++){
    age[i]+=dt;
    const u=age[i];
    key(i,Math.max(0,Math.min(u/55,1,(170-u)/100)));
    if(u<260)waiting[i].forEach((b,j)=>{
      const start=data.queue[j+1]??data.queue[j];
      const spread=Math.min(33,start+.75);
      const t=u<45?T.MathUtils.lerp(start,spread,u/45):T.MathUtils.lerp(spread,data.queue[j],Math.max(0,Math.min(1,(u-100)/140)));
      seat(b,i,t)
    })
   }
   for(const f of air){
    f.t+=dt;
    const progress=Math.max(0,(f.t-20)/860);
    onRoute(f.b,f.i,Math.min(1,progress))
   }
   for(let a=0;a<air.length;a++)for(let b=0;b<a;b++){
    const p=air[a],q=air[b];
    if(p.i!==q.i&&Math.abs(p.b.position.x)<20&&p.b.position.distanceTo(q.b.position)<=16){
      auto=false;halt=true;
      $('hint').textContent='Collision at the crossing. Pause, collect the balls and reset 2 + 1.';
      counts();return
    }
   }
   for(const f of [...air]){
    const i=1-f.i,list=waiting[i],t=data.queue[list.length];
    if(f.b.position.x*sides[i]>=132-t-.05&&f.b.position.y<82&&f.t>650){
     seat(f.b,i,t);list.push(f.b);air.splice(air.indexOf(f),1);
     counts();
     if(!air.length&&!auto)$('hint').textContent=list.length===3?'Three on one side. Strike the full side once to recover.':'Ready. Lead with the side holding two.'
    }
   }
  }
  function tick(t){
   let delta=Math.min(250,Math.max(0,t-clock));clock=t;
   while(delta>0&&!halt){const dt=Math.min(6,delta);step(dt);delta-=dt}
   draw();raf=!halt&&(auto||air.length||Math.min(...age)<260)?requestAnimationFrame(tick):0
  }
  function wake(){if(!raf){clock=performance.now();raf=requestAnimationFrame(tick)}}
  $('left').onclick=()=>hit(0);$('right').onclick=()=>hit(1);
  $('both').onclick=()=>{rest();strike(0);strike(1)};
  $('pile').onclick=()=>rest(3);$('restore').onclick=()=>rest();
  $('play').onclick=()=>{if(auto){auto=false;counts();return}rest();auto=true;counts();wake()};
  window.addEventListener('keydown',e=>{
   if(mode==='board'&&!e.repeat&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&['KeyF','KeyJ'].includes(e.code))hit(+(e.code==='KeyJ'))
  });
  function stroke(){
   const f=+$('stroke').value/100,a=T.MathUtils.degToRad(f*data.travel);
   key(0,f);
   $('mm').textContent=(27*Math.sin(a)+14*(1-Math.cos(a))).toFixed(1)+' mm down';
   const beta=a-Math.atan(.14),advance=(8+7*Math.cos(Math.atan(.14))+28*Math.sin(Math.atan(.14))+28*Math.sin(beta))/Math.cos(beta);
   balls[0].position.set(-132,Math.max(62,43+advance),8);
   seat(balls[1],0,T.MathUtils.lerp(data.queue[1],16,Math.min(1,f*2.6)));
   $('action').textContent=f<.38?'The ball rests across two shoulders. The tip starts clear.':'The tip moves through the seat and separates the leading ball from the queue.';
   draw()
  }
  function layers(){
   const f=mode==='parts'?+$('split').value/100:0;
   solids.forEach(o=>{
    const {k,home,group}=o.userData;
    let dz=0;
    if(['Crown','Apron','LeftGuide','RightGuide'].includes(k)||group==='art')dz=56;
    if(k==='Shield')dz=113;
    if(k==='Skid')dz=-42;
    if(group==='fixing')dz=k==='Nut'?-45:161;
    if(k!=='Ball')o.position.z=home.z+dz*f;
    o.visible=!(k==='Shield'&&(!$('shield').checked||mode==='key'));
    if(mode==='key'&&(o.position.x>40||['Crown','LeftGuide','RightGuide','UpRight'].includes(k)||group==='fixing'||k==='UpLeft'||(k==='Cheek'&&home.x< -132)))o.visible=false;
   });
   draw()
  }
  function frame(){
   orbit.zoom=1;display.resetPan();orbit.yaw=.09;orbit.pitch=1.24;target=new T.Vector3(0,136,35);extent=[445,355];
   if(mode==='key'){orbit.yaw=-1.24;orbit.pitch=.47;target.set(-132,43,38);extent=[144,125]}
   if(mode==='parts'){orbit.yaw=.55;orbit.pitch=.51;target.set(0,122,85);extent=[585,515]}
   draw()
  }
  function inspect(which){
   mode=which;rest();
   $('practice').hidden=mode!=='board';$('mechanism').hidden=mode!=='key';$('layers').hidden=mode!=='parts';
   $('shield').disabled=mode==='key';
   document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',mode===b.dataset.mode));
   layers();if(mode==='key')stroke();frame()
  }
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>inspect(b.dataset.mode));
  $('shield').onchange=layers;$('split').oninput=layers;$('stroke').oninput=stroke;
  function tap(e){
   if(mode!=='board')return;
   const box=host.getBoundingClientRect(),ray=new T.Raycaster();
   ray.setFromCamera({x:2*(e.clientX-box.left)/box.width-1,y:1-2*(e.clientY-box.top)/box.height},display.camera);
   const found=ray.intersectObjects(pads,false)[0];if(found)hit(pads.indexOf(found.object))
  }

  return {draw, reset: frame, start() {
    inspect(mode);
  }, actions: {tap}};
}
