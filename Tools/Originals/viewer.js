function createProject({T, $, data, host, scene, camera, renderer, display, orbit}) {
  let mode,items=[],centre=new T.Vector3(),fit=[1200,1200];
  const geos={},mats={};
  for(const [key,[verts,faces]] of Object.entries(data.meshes)){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(verts.flat(),3));g.setIndex(faces.flat());
   if(key.startsWith('sphere'))g.computeVertexNormals();
   g.computeBoundingBox();geos[key]=g
  }
  const colors={Maple:0xe9bd87,Walnut:0x804729,Red:0xd63927,Green:0x1b8c5a,Blue:0x2678b6,Teal:0x087b7c,Gold:0xf9ac27,Coral:0xe66540,Lime:0x8dbf54,Yellow:0xf3cb45,Steel:0x4d6366,Cord:0x607a83,Highlight:0xe14512};
  function material(name,flat=true){
   return mats[name+flat]??=new T.MeshPhongMaterial({color:colors[name],shininess:flat?14:52,specular:flat?0x111111:0x888888,flatShading:flat,side:T.DoubleSide});
  }
  {% if not newton %}for(const [id,v] of Object.entries(data.views))$('mode').add(new Option(v[4],id));
  {% endif %}
  function look(){
   camera.position.copy(centre).addScaledVector(display.direction(),4800);
   camera.lookAt(centre);camera.updateMatrixWorld()
  }
  function draw() {
    display.frame(centre,fit);
  }
  {% set framed = 'visible' if newton else 'items' %}function frame(keepZoom=false){
   if(!items.length)return;
   const bb=new T.Box3();
  {% if newton %} const visible=items.filter(a=>a.mesh.visible);
  {% endif %} for(const a of {{ framed }}){a.mesh.updateMatrixWorld();bb.union(a.mesh.geometry.boundingBox.clone().applyMatrix4(a.mesh.matrixWorld))}
   bb.getCenter(centre);look();
   const screen=new T.Box3(),pt=new T.Vector3();
   for(const a of {{ framed }}){
     const matrix=camera.matrixWorldInverse.clone().multiply(a.mesh.matrixWorld);
     const v=a.mesh.geometry.attributes.position;
     for(let j=0;j<v.count;j++)screen.expandByPoint(pt.fromBufferAttribute(v,j).applyMatrix4(matrix))
   }
   const size=screen.getSize(new T.Vector3());
   fit=[Math.max(size.x*1.14,100),Math.max(size.y*1.16,100)];
   centre.add(screen.getCenter(pt).setZ(0).applyQuaternion(camera.quaternion));
   if(!keepZoom){orbit.zoom=1;display.resetPan()}
   draw()
  }
  function initialAngle(){
   const [x,y,z]=data.views[mode][0];
   orbit.yaw=Math.atan2(x,-y);
   orbit.pitch=Math.atan2(z,Math.hypot(x,y));
  }
  {% if newton %}
  const ray=new T.Raycaster();
  let pairs,animation=null,elapsed=0,previousTime=null;
  function highlight(index){
   for(const item of items)if(item.role==='line'){
     item.mesh.material=material(item.index===index?'Highlight':'Cord');
     item.mesh.scale.set(index===item.index?1.75:1,index===item.index?1.75:1,1)
   }
  }
  function pull(pair,value){
   const {positive,negative,splice,axis}=pair;
   positive.mesh.position.z=424+value;
   negative.mesh.position.z=424-value;
   splice.travel=positive.mesh.position.z-positive.origin.z;
   splice.mesh.position[axis]=splice.origin[axis]+splice.travel
  }
  function pauseWave(){
   if(animation!==null)cancelAnimationFrame(animation);
   animation=previousTime=null;
   $('play').textContent='Play'
  }
  function wave(now){
   if(previousTime!==null)elapsed+=now-previousTime;
   previousTime=now;
   // Blend from the current pose, then advance one pair every 400 ms.
   const blend=T.MathUtils.smoothstep(elapsed,0,550);
   for(const [i,pair] of pairs.entries()){
     const phase=2*Math.PI*((elapsed-550)/400-i)/pairs.length;
     // Follow the front face left to right, then the right face front to back.
     const offset=(i<5?160:-160)*Math.cos(phase);
     pull(pair,T.MathUtils.lerp(pair.start,offset,blend))
   }
   renderer.render(scene,camera);
   animation=requestAnimationFrame(wave)
  }
  $('play').onclick=()=>{
   if(animation!==null){pauseWave();return}
   if(!elapsed)for(const pair of pairs)pair.start=pair.positive.mesh.position.z-424;
   highlight(-1);
   $('play').textContent='Pause';
   animation=requestAnimationFrame(wave)
  };
  function updateAssembly(keepZoom=false){
   const end=Number($('assembly').value),hardware=$('rig').checked,t=Number($('explode').value);
   const strung=!end&&t===0;
   // Use the entire slider after skipping the initial panel withdrawal.
   const first=end===0?0:end===1?(hardware?15:32):(hardware?55:70);
   const stage=first+(100-first)*t/100;
   $('full').setAttribute('aria-pressed',String(strung&&hardware));
   $('exploded').setAttribute('aria-pressed',String(!end&&t===100&&hardware));
   $('rigLabel').textContent=strung?'Show balls, cords, clips & hardware':'Show hardware & dowels';
   $('percent').textContent=t+'%';
   $('explode').setAttribute('aria-valuetext',$('percent').textContent);
   $('play').disabled=!strung||!hardware;
   if($('play').disabled){pauseWave();highlight(-1)}
   $('layers').textContent=end===3?'Three tabs fit into the top panel and three into the bottom. The uprights have slots for the tabs on side panel A.':
     end===2?'Two tabs fit into the top panel and two into the bottom. The tabs on the uprights fit into side panel B.':
     end===1?'The cover sits over Ø35 mm pockets. Each pocket aligns with two Ø7 mm holes in the face.':
     t?'The cords, balls and clips are hidden. The rails separate last.':'Choose Exploded to take the frame apart, or move the slider a little at a time.';
   for(const [i,a] of items.entries()){
     const {mesh,origin,shift,role}=a;
     const loose=role==='line'||role==='handle'||role==='guide';
    const inView=!end||shift.z===end;
     mesh.visible=inView&&(role==='frame'||(hardware&&(!loose||strung)));
     if(!mesh.visible||loose)continue;
     mesh.position.copy(origin);
     if(role==='splice'&&strung)mesh.position[a.index<5?'y':'x']+=a.travel||0;
     // An isolated panel need not move away from the rest of the frame.
     const path=data.explosion[i];
     for(const [start,finish,x,y,z] of (end?path.slice(1):path)){
       const progress=Math.max(0,Math.min(1,(stage-start)/(finish-start)));
       mesh.position.x+=x*progress;
       mesh.position.y+=y*progress;
       mesh.position.z+=z*progress;
     }
   }
   frame(keepZoom)
  }
  function preset(percent){
   $('assembly').value='0';$('rig').checked=true;$('explode').value=percent;
   updateAssembly()
  }
  $('full').onclick=()=>preset(0);
  $('exploded').onclick=()=>preset(100);
  $('assembly').onchange=()=>updateAssembly();
  $('rig').onchange=()=>updateAssembly(true);
  $('explode').oninput=()=>updateAssembly(true);
  {% elif puzzle %}function arrange(){
   const t=Number($('amount').value)/100;
   for(const a of items){
     a.mesh.position.copy(a.origin).addScaledVector(a.shift,t);
   }
   frame()
  }
  {% endif %}function choose(next){
   mode=next;
   initialAngle();
   const info=data.views[mode];$('heading').textContent=info[4];$('note').textContent=info[5];
   for(const a of items)scene.remove(a.mesh);
   items=data.models[mode].map(([key,color,mat,shift,role,index])=>{
     const mesh=new T.Mesh(geos[key],material(color,!key.startsWith('sphere')));
     if((role==="wood"||role==="frame"))display.outline(mesh);
     mesh.applyMatrix4(new T.Matrix4().set(...mat.flat()));scene.add(mesh);
     return {mesh,origin:mesh.position.clone(),shift:new T.Vector3(...shift){% if newton %},role,index,
       sign:Math.sign(index<5?mesh.position.y:mesh.position.x){% endif %}}
   });
  {% if newton %}
   pauseWave();elapsed=0;
   pairs=items.filter(a=>a.role==='splice').map(splice=>{
     const handles=items.filter(a=>a.role==='handle'&&a.index===splice.index);
     return {splice,axis:splice.index<5?'y':'x',positive:handles.find(a=>a.sign===1),negative:handles.find(a=>a.sign===-1)}
   });
   preset(0);
  {% else %}
   $('mode').value=mode;
  {% if puzzle %}
   $('split').hidden=mode!=='fit';
   $('amount').value=0;
  {% endif %}
   frame();
  {% endif %}
  }
  {% if not newton %}$('mode').onchange=e=>choose(e.target.value);
  {% if puzzle %}$('amount').oninput=arrange;
  {% endif %}$('persp').onclick=()=>{initialAngle();frame()};
  $('top').onclick=()=>{orbit.yaw=0;orbit.pitch=Math.PI/2-.0001;frame()};
  $('side').onclick=()=>{orbit.yaw=orbit.pitch=0;frame()};
  {% endif %}
  {% if newton %}function begin(e){
   if($('play').disabled)return;
   if(Math.abs(Math.cos(orbit.pitch))<.1)return;
   const r=host.getBoundingClientRect();
   ray.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),display.camera);
   const hit=ray.intersectObjects(items.filter(a=>a.mesh.visible).map(a=>a.mesh),false)[0];
   const a=hit&&items.find(v=>v.mesh===hit.object);
   if(!a||a.role!=='handle')return;
   pauseWave();elapsed=0;highlight(a.index);draw();
   // Drag in a vertical plane through the handle, using the active projection.
   const normal=display.camera.getWorldDirection(new T.Vector3()).setZ(0).normalize();
   const plane=new T.Plane().setFromNormalAndCoplanarPoint(normal,a.mesh.position);
   const ndc=a.mesh.position.clone().project(display.camera);
   return {move(event){
     const y=ndc.y-2*(event.clientY-e.clientY)/host.clientHeight;
     ray.setFromCamera(new T.Vector2(ndc.x,y),display.camera);
     const p=ray.ray.intersectPlane(plane,new T.Vector3());
     if(p){pull(pairs[a.index],T.MathUtils.clamp((p.z-424)*a.sign,-225,225));draw()}
   }};
  }
  {% endif %}

  return {draw, reset: () => choose(mode), start: () => choose(Object.keys(data.views)[0]),
    resize: () => frame(true),
    {% if newton %}actions: {begin},
    get items() { return items }, get pairs() { return pairs }, get elapsed() { return elapsed }{% endif %}
  };
}
