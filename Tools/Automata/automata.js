function createProject({T, $, data, canvas, scene, camera, display, orbit}) {
  const cascade=data.name==='Three-Gear-Cascade',key=data.name==='Step-Key',tides=data.name==='Twin-Tides',weave=data.name==='Crossweave';
  const world=new T.Matrix4().set(...data.world.flat());
  const geometry={},materials={},parts=[],handles=[];
  const root=new T.Group();scene.add(root);
  root.matrixAutoUpdate=false;root.matrix.copy(world);
  const deg=Math.PI/180;
  const noShadow=new T.MeshDepthMaterial({depthWrite:false,colorWrite:false,alphaTest:1,opacity:0});
  for(const [k,c,m,g,l] of data.parts){
   if(!geometry[k]){
    const [points,faces]=data.meshes[k],geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(points.flat(),3));
    geo.setIndex(faces.flat());geo.computeVertexNormals();geometry[k]=geo
   }
   const glass=c==='Glass',id=c+(k==='Marble'?'ball':'');
   if(!materials[id])materials[id]=new T.MeshPhongMaterial({
    color:data.colors[c],flatShading:k!=='Marble',side:T.DoubleSide,
    transparent:glass,opacity:glass?.1:1,depthWrite:!glass,
    shininess:glass?90:k==='Marble'?50:9,specular:glass?0x637b80:0x282321
   });
   const o=new T.Mesh(geometry[k],materials[id]);
   o.matrixAutoUpdate=false;
   if(cascade&&k==='Deck'){
    // Highlight the actual pocket floor in Guide, including under flat lighting.
    const [points,faces]=data.meshes[k],floor=new T.BufferGeometry();
    floor.setAttribute('position',o.geometry.attributes.position);
    floor.setIndex(faces.filter(f=>f.every(i=>points[i][2]===5)).flat());
    const ink=new T.Mesh(floor,new T.MeshBasicMaterial({color:0x835336}));
    ink.position.z=.04;ink.visible=false;o.add(ink);o.userData.marker=ink
   }
   if(k==='GuidePin'){
    const col=['Teal','Amber','Mint'][Number(g.slice(-1))];
    const marker=new T.Mesh(new T.RingGeometry(2.2,3.8,24),new T.MeshBasicMaterial({color:data.colors[col],side:T.DoubleSide}));
    marker.position.z=15;marker.visible=false;o.add(marker);o.userData.marker=marker
   }
   if(glass){
    o.customDepthMaterial=noShadow;o.renderOrder=3;
    o.add(new T.LineSegments(new T.EdgesGeometry(o.geometry,38),
          new T.LineBasicMaterial({color:0x427782,transparent:true,opacity:.58})))
   }
   if(['Handle','HandlePeg','PalmGrip','Touch'].includes(k))handles.push(o);
   root.add(o);
   parts.push({o,k,c,g,l,base:new T.Matrix4().set(...m.flat())})
  }
  let phase=data.initial,mode='case',extent,target,running=false,until=0,frameId=0,time;
  if(cascade||tides){
   const button=document.createElement('button');
   button.dataset.mode='guide';
   button.textContent=tides?'Wheels':'Guide';
   document.querySelector('[data-mode="parts"]').before(button)
  }
  const total=cascade?1800:tides?1080:720;
  const counts=cascade?[3,2,1]:tides?[5,3,1]:weave?[5,1]:[4,1];
   const hand=new T.Group();
  if(cascade){
  for(const [inner,opacity] of [[0,.16],[43.5,.9]]){
    const disc=new T.Mesh(new T.RingGeometry(inner,45,80),new T.MeshBasicMaterial({
     color:0x007e77,transparent:true,opacity,depthWrite:false,side:T.DoubleSide}));
    disc.customDepthMaterial=noShadow;disc.renderOrder=4;hand.add(disc)
  }
  hand.position.z=18;
  parts.find(({k})=>k==='PalmGrip').o.add(hand);
  }
  for(const n of counts)$('count').add(new Option(String(n),n));
  function position(){
   const p=phase===1?1:phase-Math.floor(phase),tracks={};
   for(const [name,series] of Object.entries(data.samples)){
    const f=p*(series.length-1),i=Math.min(series.length-2,Math.floor(f)),u=series[i].map((v,j)=>v+(series[i+1][j]-v)*(f-i));
    const mat=new T.Matrix4().makeRotationFromEuler(new T.Euler((u[4]||0)*deg,0,u[3]*deg,'ZYX'));
    tracks[name]=mat.setPosition(u[0],u[1],u[2])
   }
   const n=+$('count').value,gap=+$('gap').value;
   for(const {o,k,c,g,l,base} of parts){
    o.visible=true;
    if(g&&/^(ball|counter|carrier)/.test(g)&&Number(g.slice(-1))>=n)o.visible=false;
    if(mode==='open'&&(c==='Glass'||k==='Keeper'||(weave&&(l===6||k==='Star'))))o.visible=false;
    if(o.userData.marker)o.userData.marker.visible=mode==='guide';
    if(tides&&mode==='open')o.visible=o.visible&&l<3;
    if(mode==='guide')o.visible=o.visible&&(tides?l<2:['Deck','GuidePin','Sun'].includes(k));
    if(mode==='drive'){
     if(key)o.visible=o.visible&&['Back','Return','LowTurn','HighTurn','Pier','Marble','Plinth'].includes(k);
     else if(tides)o.visible=l<0;
     else if(cascade)o.visible=l<0||['SunAxle','CrankAxle','DriveTip','Handle','HandlePeg','PalmGrip'].includes(k);
     else o.visible=l<0||['LeftAxle','CrankAxle'].includes(k)
    }
    o.matrix.copy(base);
    if(c==='Glass')o.matrix.elements[14]+=.05;
    if(g)o.matrix.premultiply(tracks[g]);
    if(mode==='parts'){
     if(key&&(k==='Roof'||(k==='Keeper'&&base.elements[13]>190)))o.matrix.elements[13]+=gap*1.35;
     else o.matrix.elements[14]+=l*gap*.86
    }
    o.matrixWorldNeedsUpdate=true
   }
   $('spacing').textContent=gap+'%';
   $('path').value=Math.round(p*10000);
   hand.visible=mode==='case'&&$('hand').checked;
   $('position').textContent=cascade?(p*total/360).toFixed(2)+' turns':key?(Math.round(tracks.lift.elements[13]*10)/10)+' mm lift':Math.round(total*p)+'°';
   if(key){
    const f=p*4%1;
    $('state').textContent=(Math.floor(p*4)%4+1)+' / 4 · '+(f<.22?'Press the key':f<.62?'Roll onto the ledges':f<.82?'Release the key':'Settle on the next step');
   }else if(cascade){
    const f=p*2%1;
    $('state').textContent='Teal gear · '+(Math.min(f,1-f)<.04?'At the crossing':p<.5?'Left wheel':'Right wheel')
   }else if(tides){
    const x=tracks.counter0.elements[12];
    $('state').textContent='Red boat · '+(Math.abs(x)<12?'At the crossing':x<0?'Rainier':'St. Helens')
   }else $('state').textContent='Red counter · '+(Math.abs(Math.sin(p*2*Math.PI))<.24?'At the crossing':p<.5?'Left wheel':'Right wheel');
   draw()
  }
  function fit(){
   const axis=new T.Vector3(...data.views.case[0]).normalize();
   orbit.yaw=mode==='guide'?0:mode==='parts'?.76:Math.atan2(axis.x,-axis.y);
   orbit.pitch=mode==='parts'?(weave?.6:.42):mode==='guide'?1.5:mode==='drive'?(key?1.05:1.44):Math.asin(axis.z);
   orbit.zoom=1;display.resetPan();
   root.updateMatrixWorld(true);
   const b=new T.Box3();
   for(const {o} of parts)if(o.visible)b.expandByObject(o,true);
   target=b.getCenter(new T.Vector3());
   extent=b.getSize(new T.Vector3()).length();draw()
  }
  function draw() {
    const [width,height]=mode==='parts'?[1.09,1.09]:key?[.86,.78]:[.945,.71];
    display.frame(target,[extent*width,extent*height],extent);
  }
  function view(name){
   mode=name;
   document.querySelectorAll('button[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(name===b.dataset.mode)));
   $('handLabel').hidden=$('closest').hidden=!cascade||mode!=='case';
   $('separation').hidden=mode!=='parts';
   $('hint').textContent={
     case:tides?'Drag the gold handle or press Play. Three turns take each boat round both islands.':cascade?'Drag the grip clockwise. Closest pass shows a 90 mm circle around it at the window edge.':key?'Click the key or choose Press once. A full stroke moves each marble one step.':'Drag the red crank by its grip. The slider lets you examine a handoff slowly.',
     open:tides?'The boats and water lift away here. Each dark runner follows the channel with a brass pin sticking up through the slot.':cascade?'Point the handle to the right, then lift the clear lid straight up.':key?'The front window and roof lift off separately.':'Both slotted wheels are hidden. Move the slider to see how each runner follows the figure-eight channel.',
     drive:tides?'The small input gear drives the right wheel. The two large gears turn the slotted wheels in opposite directions.':cascade?'The 56-tooth input drives the right 40-tooth timing wheel. The left one turns the other way.':key?'The highest ledge feeds the rear lane. The two sloping end blocks turn the marble back towards the first step.':'Two equal gears behind the deck keep the shafts turning at the same speed in opposite directions.',
     guide:tides?'The slots push the sleeves from below. At the crossing, a sleeve leaves one wheel and enters the other.':'The travelling gears are hidden. Choose one traveller and move the slider through the middle to follow its three dowels.',
     parts:'Drag Separation to spread the layers along the assembly axis.'
   }[name];
   position();fit()
  }
  function pause(){
   cancelAnimationFrame(frameId);running=false;$('play').textContent='Play'
  }
  function animate(now){
   if(!running)return;
   const dt=Math.max(0,Math.min(.5,(now-time)/1000));time=now;
   phase+=dt/data.cycle;
   if(phase>=until){phase=until;pause()}
   position();
   if(running)frameId=requestAnimationFrame(animate)
  }
  function go(end){
   pause();running=true;until=end;time=performance.now();$('play').textContent='Pause';
   frameId=requestAnimationFrame(animate)
  }
  function once(){
   if(key){phase=Math.floor(phase*4+.00001)/4;go(phase+.25)}
   else go(phase+(cascade||tides?360:30)/total)
  }
  $('hand').onchange=position;
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  $('play').onclick=()=>running?pause():go(Infinity);
  $('once').onclick=once;
  $('restart').onclick=()=>{pause();phase=0;position()};
  $('closest').onclick=()=>{
   pause();phase=(Math.floor(phase*5)+.5)/5;
   $('hand').checked=true;position();fit();orbit.yaw=0;orbit.pitch=1.565;draw()
  };

  $('path').oninput=()=>{pause();phase=+$('path').value/10000;position()};
  $('gap').oninput=()=>{position();fit()};
  $('count').onchange=position;
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>view(b.dataset.mode));
  const ray=new T.Raycaster();
  function cast(e){
   const b=canvas.getBoundingClientRect();
   ray.setFromCamera({x:2*(e.clientX-b.left)/b.width-1,y:1-2*(e.clientY-b.top)/b.height},camera);
  }
  function angle(){
   const r=ray.ray.clone().applyMatrix4(world.clone().invert());
   const v=r.intersectPlane(new T.Plane(new T.Vector3(0,0,1),-(cascade?81:tides?87:88)),new T.Vector3());
   return v?Math.atan2(v.y,v.x-(cascade?272:tides?224:84)):0
  }
  function begin(e){
   if(mode!=='case')return;
   cast(e);
   if(!ray.intersectObjects(handles,false).length)return;
   if(key){once();return false}
   pause();
   let previous=angle();
   return {move(event){
    cast(event);const a=angle(),da=a-previous;previous=a;
    phase-=Math.atan2(Math.sin(da),Math.cos(da))/deg/total;position()
   }};
  }

  return {draw, reset: fit, start: () => view('case'), actions: {begin}};
}
