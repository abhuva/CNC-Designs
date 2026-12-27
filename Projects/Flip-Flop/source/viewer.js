function createProject({T, $, data, scene, display, orbit}) {
  let mode='wood',target,extent,timer=0,sign=1,ball;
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

  const rotor=new T.Group();
  rotor.position.z=data.pivot;scene.add(rotor);
  const clear=new T.MeshPhongMaterial({color:0x84e8ef,transparent:true,opacity:.20,depthWrite:false,shininess:85});
  data.case.forEach(([name,k,c,pose],i)=>{
   const o=new T.Mesh(geo[k],materials[c]);
   o.name=name;o.castShadow=o.receiveShadow=true;
   const m=new T.Matrix4().set(...pose.flat());
   if(groups[i]==='rotor')m.premultiply(new T.Matrix4().makeTranslation(0,0,-data.pivot));
   m.decompose(o.position,o.quaternion,o.scale);
   o.userData={k,c,origin:o.position.clone()};
   (groups[i]==='rotor'?rotor:scene).add(o);solids.push(o);
   if(k==='Ball')ball=o
  });
  // Rounded Ø10 study rods. Endpoints are checked in checks.py.
  const probes=new T.Group();
  scene.add(probes);
  const red=new T.MeshPhongMaterial({color:0xe63428,emissive:0x7d0707});
  const ghost=new T.MeshPhongMaterial({color:0xa3bcba,transparent:true,opacity:.14,depthWrite:false});
  for(const [start,end] of data.probes){
   const a=new T.Vector3(...start), b=new T.Vector3(...end);
   a.lerp(b,-.23);
   const rod=new T.Mesh(new T.CylinderGeometry(5,5,a.distanceTo(b),32),red);
   rod.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),b.clone().sub(a).normalize());
   rod.position.lerpVectors(a,b,.5);probes.add(rod);
   for(const p of [a,b]){
    const cap=new T.Mesh(new T.SphereGeometry(5,24,16),red);
    cap.position.copy(p);probes.add(cap)
   }
  }
  const last=data.route.length-1, path=$('path');
  path.max=last;
  const notes={
   access:['Two open paths','The red Ø10 mm rods reach the rocker at +22°. About 165 mm from the top and 185 mm from the right mouth along these particular lines. These are geometric examples, not child reach limits.'],
   wood:['Wooden front','The teal frame holds a sliding insert. The feed ramp sits under the opening and guides the ball away from the player.'],
   clear:['Clear front','Only the insert changes. The wooden frame and the separate inner bearing plate stay in place.'],
   cut:['Seven-layer rocker','Casing and bearing carrier hidden. The ball passes the nose, loads one cradle and leaves the opposite arm high for the next turn.'],
   parts:['Removable modules','Rotate to see both rear keys. Turn each bar horizontal and withdraw the key. Lift off the lid and slide the front up. The teal bezel stays glued in place. It’s shown separated to reveal the insert.']
  };
  function frame(){
   orbit.zoom=1;display.resetPan();orbit.yaw=mode==='cut'?-.21:.36;orbit.pitch=mode==='cut'?.19:.49;
   target=new T.Vector3(0,-95,150);extent=[580,525];
   if(mode==='access'){orbit.pitch=.46;orbit.yaw=-.70;extent=[600,560]}
   if(mode==='parts'){target.set(0,-30,243);extent=[790,785];orbit.yaw=.78;orbit.pitch=.37}
   draw()
  }
  function inspect(which){
   mode=which;
   const parts=mode==='parts', cut=mode==='cut';
   const access=mode==='access';
   probes.visible=access;
   $('access').setAttribute('aria-pressed',access);
   $('access').textContent=access?'Back to cutaway':'Inspect access paths';
   if(parts||access)stop();
   document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
   $('motion').hidden=parts||access;
   [$('heading').textContent,$('note').textContent]=notes[mode];
   solids.forEach((o,i)=>{
    const {k,c,origin}=o.userData;
    o.position.copy(origin);
    o.visible=!(cut&&(['Infill','Bezel','Hood','Lid','LidCleat','Receiver','Side','FeedCheek'].includes(k)||['key','carrier'].includes(groups[i])));
    o.material=mode==='clear'&&k==='Infill'?clear:materials[c];
    if(access){
     if(k==='Ball')o.visible=false;
     if(['Lid','FeedCheek','Infill','Bezel','Side','Hood','Guard','Spacer','Receiver','LidCleat'].includes(k))o.material=ghost
    }
    o.castShadow=!o.material.transparent;
    if(parts){
     if(groups[i]==='lid')o.position.z+=210;
     if(groups[i]==='key')o.position.y+=213;
     if(groups[i]==='panel'){o.position.y-=126;o.position.z+=105}
     if(k==='Bezel')o.position.y-=183;
     if(k==='Ball')o.visible=false
    }
   });
   position();frame()
  }
  function position(){
   const i=+path.value,[x,y,z,angle]=data.route[i],a=angle*sign;
   rotor.rotation.y=T.MathUtils.degToRad(data.angle-(probes.visible?data.angle:a));
   ball.position.set(x*sign,y,z);
   $('tilt').textContent='Rocker '+(a>0?'+':'')+a.toFixed(1)+'°';
   $('phase').textContent=!i?'Ready':i===last?'Caught':i<96?'Feed':i<184?'Rocker':'Return';
   $('direction').textContent=sign>0?'Right cup →':'← Left cup';
   $('direction').classList.toggle('left',sign<0);
   $('play').textContent=timer?'Pause':i===last?'Drop again':i?'Resume':'Drop ball';
   draw()
  }
  function stop(){cancelAnimationFrame(timer);timer=0}
  $('play').onclick=()=>{
   if(timer){stop();position();return}
   if(+path.value===last){sign*=-1;path.value=0}
   const start=performance.now(),from=+path.value;
   function tick(now){
    path.value=Math.min(last,from+Math.max(0,Math.floor((now-start)/9)));
    timer=+path.value===last?0:requestAnimationFrame(tick);
    position()
   }
   tick(start)
  };
  path.oninput=()=>{stop();position()};
  $('restart').onclick=()=>{stop();path.value=0;position()};
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>inspect(b.dataset.mode));
  $('access').onclick=()=>inspect(mode==='access'?'cut':'access');

  return {draw, reset: frame, start() {
    inspect(mode);
  }};
}
