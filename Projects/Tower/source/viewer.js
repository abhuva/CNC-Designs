function createProject({T, $, data, scene, display, orbit}) {
  let mode='tower',target,extent,timer,steps,rows,selected,route,ball;
  const solids=[],geo={},materials={},groups=data.groups;
  for(const [key,[verts,faces]] of Object.entries(data.meshes)){
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts.flat(),3));
   g.setIndex(faces.flat());g.computeVertexNormals();geo[key]=g
  }
  for(const [k,color] of Object.entries({Birch:0xe6b77c,Hub:0xac6c39,Teal:0x138780,Lake:0x246ca5,Amber:0xffae38,Vermilion:0xec4825})){
   materials[k]=new T.MeshPhongMaterial({color,shininess:k==='Vermilion'?58:15,flatShading:k!=='Vermilion',specular:k==='Vermilion'?0x999999:0x111111})
  }
  function draw() {
    display.frame(target,extent);
  }
  const pin=data.pin,span=2*pin;
  const sign=i=>i%2?-1:1, height=i=>50+28*rows[i], tall=()=>+$('levels').value===2;
  const move=(x,y,z)=>new T.Matrix4().makeTranslation(x,y,z);
  function pose(i){
   const p=move(-pin*sign(i),0,height(i));
   p.multiply(new T.Matrix4().makeRotationZ(i%2?Math.PI:0));
   p.multiply(new T.Matrix4().makeRotationY(Math.atan2(data.grid*steps[i],span)));
   return p.multiply(move(pin,0,36))
  }
  function centre(i,x){
   const mat=pose(i),m=mat.elements,z=Math.sqrt(700);
   return new T.Vector3((x-m[12]-m[8]*z)/m[0],0,z).applyMatrix4(mat)
  }
  function add(k,c,m){
   const obj=new T.Mesh(geo[k],materials[c]);
   if(['Birch','Teal','Lake'].includes(c))display.outline(obj);
   obj.applyMatrix4(m);scene.add(obj);solids.push(obj);return obj
  }
  function group(name,mat,split=0){
   for(const [k,c,m] of groups[name]){
     const local=new T.Matrix4().set(...m.flat());
     if(split){
       const delta={Stop:106,Fence:64,Pivot:-97,Slide:-97}[k]||0;
       local.elements[14]+=delta*split;
       if(k==='Fence')local.elements[13]+=Math.sign(m[1][3])*50*split;
     }
     add(k,c,mat.clone().multiply(local))
   }
  }
  function options(id,from,to,current,text){
   const el=$(id);el.replaceChildren();
   for(let i=from;i<=to;i++)el.add(new Option(text(i),i));
   el.value=current
  }
  function setup(n){
   const limit=tall()?7:3;
   options('count',1,limit,n,i=>String(i));
   rows=Array.from({length:n},(_,i)=>(tall()?47:21)-7*i);
   steps=rows.map(()=>1);selected=0;
   if(n===1&&mode==='transfer')mode='ramp';
   rebuild(true)
  }
  function stop(){
   cancelAnimationFrame(timer);timer=null;$('play').textContent='Play path'
  }
  function rebuild(refit=false){
   stop();
   const n=rows.length,last=n-1;
   const transfer=mode==='transfer',single=mode==='ramp',split=single?+$('split').value/100:0;
   if(transfer)selected=Math.min(selected,last-1);
   const i=selected;
   document.querySelectorAll('nav button').forEach(b=>{
     b.disabled=b.dataset.mode==='transfer'&&n===1;b.setAttribute('aria-pressed',String(b.dataset.mode===mode))
   });
   options('which',0,transfer?last-1:last,i,j=>'Ramp '+(j+1)+' · '+(j===last?'Catch':sign(j)>0?'Right drop':'Left drop'));
   options('row',i===last?3:rows[i+1]+7,i===0?(tall()?47:21):rows[i-1]-7,rows[i],j=>'Row '+(j+1));
   $('angle').value=steps[i];
   $('size').textContent=(tall()?1492:764)+' mm high · '+data.opening+' mm open front';
   $('heading').textContent=transfer?'Two-ramp transfer':single?'Ramp construction':n+(n===1?' ramp':' ramps');
   $('wood').hidden=mode!=='tower';$('separate').hidden=!single;
   $('note').textContent=single?'The round bore is the pivot. The short slot takes up the change in pin spacing.':
   transfer?'The outlet stop sits 16 mm further in than the receiving stop. Both ends have side fences.':
   'Count rows from the bottom. Space high pins at least seven rows apart. Move lower ramps down first.';
   const left=rows[i]+1-(sign(i)<0?steps[i]:0),right=rows[i]+1-(sign(i)>0?steps[i]:0);
   $('pins').innerHTML='<div>Left pin <span>Row '+left+'</span></div><div>Right pin <span>Row '+right+'</span></div><div>Fall over '+span+' mm <span>'+steps[i]*28+' mm</span></div>';
   for(const obj of solids)scene.remove(obj);solids.length=0;
   if(!single&&!transfer&&!$('hide').checked){
     group('base',new T.Matrix4());if(tall())group('upper',new T.Matrix4())
   }
   const start=mode==='tower'?0:i,end=single?i:transfer?i+1:last;
   route=[];
   for(let j=start;j<=end;j++){
     const p=pose(j);
     group(j===last?'catch':'drop',p,split);group('fittings',p,split);
     group('pin',move(-sign(j)*pin,-split*185,height(j)-97*split));
     group('pin',move(sign(j)*pin,-split*185,height(j)-28*steps[j]-97*split));
     const a=centre(j,-sign(j)*(j===0?180:367)),b=centre(j,sign(j)*367);
     route.push({a,b,j,time:[2,1.7,1.22][steps[j]]});
     if(j<end)route.push({a:b,b:centre(j+1,sign(j)*367),j,time:.40,drop:true})
   }
   ball=add('Ball','Vermilion',new T.Matrix4());
   ball.visible=!split;
   const level=route.some(seg=>!steps[seg.j]&&!seg.drop);
   $('play').disabled=level||!!split;$('path').disabled=$('restart').disabled=!!split;
   $('motion').textContent=split?'Reassemble the ramp to trace the path.':level?'A level ramp needs a push. Use Position to trace the path manually.':'Follow the intended route through the visible ramps.';
   if(refit){
     orbit.zoom=1;display.resetPan();orbit.yaw=single?-.54:transfer?.3:.18;orbit.pitch=single?.8:transfer?.54:.32;
     extent=single?[1220,680]:tall()?[1550,1840]:[1470,1170];
   }
   if(transfer)extent=[1150,Math.max(860,height(start)-height(end)+580)];
   target=mode==='tower'?new T.Vector3(0,0,tall()?708:368):new T.Vector3(0,0,(height(start)+height(end))/2+35);
   $('path').value=0;position()
  }
  function position(){
   let t=+$('path').value/1000*route.reduce((a,b)=>a+b.time,0);
   for(const seg of route){
    if(t<=seg.time||seg===route.at(-1)){
     const f=Math.min(1,t/seg.time);
     ball.position.lerpVectors(seg.a,seg.b,steps[seg.j]?f*f:f);
     $('position').textContent=seg.drop?'Drop '+(seg.j+1):'Ramp '+(seg.j+1);
     break
    }
    t-=seg.time
   }
   draw()
  }
  $('play').onclick=()=>{
   if(timer){stop();return}
   if(+$('path').value>=1000)$('path').value=0;
   const duration=1000*route.reduce((a,b)=>a+b.time,0);
   const start=performance.now()-duration*+$('path').value/1000;
   $('play').textContent='Pause';
   function tick(now){
     $('path').value=Math.min(1000,Math.max(0,1000*(now-start)/duration));position();
     if(+$('path').value<1000)timer=requestAnimationFrame(tick);else stop()
   }
   timer=requestAnimationFrame(tick)
  };
  $('path').oninput=()=>{stop();position()};
  $('restart').onclick=()=>{stop();$('path').value=0;position()};
  $('levels').onchange=()=>setup(tall()?7:3);
  $('count').onchange=e=>setup(+e.target.value);
  $('which').onchange=e=>{selected=+e.target.value;rebuild()};
  $('angle').onchange=e=>{if($('all').checked)steps.fill(+e.target.value);else steps[selected]=+e.target.value;rebuild()};
  $('row').onchange=e=>{rows[selected]=+e.target.value;rebuild()};
  $('hide').onchange=()=>rebuild();
  $('split').oninput=()=>rebuild();
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;rebuild(true)});

  return {draw, reset: ()=>{mode='tower';$('levels').value=2;$('hide').checked=false;$('all').checked=true;$('split').value=0;setup(7)}, start() {
    setup(7);
  }};
}
