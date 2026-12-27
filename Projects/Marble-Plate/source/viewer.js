function createProject({T, $, data, scene, display, orbit}) {
  const compact=data.tracks.length===3;
  const modes={
   plate:['__NUMBER__ tracks','Ø__DIAMETER__ × 25 mm. The centre sits __DISH__ mm below the rim. Each step adds height to the outside of its track.',0.49,0.78,compact?235:322,compact?193:248,0,12],
   top:['Radial spacing','The track centres run from 40 to __OUTER__ mm. Align the marbles to see the reach across one hand.',0,Math.PI/2-.0001,compact?223:310,compact?223:310,0,12],
   section:['Outer wall height','The deepest groove leaves __FLOOR__ mm of wood. The marbles rise 4 to __ABOVE__ mm above the outer walls.',0,.085,compact?117:163,compact?54:60,compact?49:69,17],
   test:['Hand test','A 44° slice keeps all the tracks. The sample has the same 25 mm height and groove depths as the full plate.',-.53,.69,compact?111:154,compact?87:119,compact?58:78,12]
  };
  let mode='plate',object;

  const wood=new T.MeshStandardMaterial({color:0xddad78,roughness:.65,side:T.DoubleSide});
  const cut=new T.MeshStandardMaterial({color:0xc4915d,roughness:.8,side:T.DoubleSide});
  const balls=data.tracks.map((t,i)=>{
   document.querySelector('tbody').insertAdjacentHTML('beforeend','<tr><td><i style="background:'+data.colours[i]+'"></i>'+(i+1)+'</td><td>'+t.radius+'</td><td>'+data.inner+'</td><td>'+t.depth+'</td></tr>');
   let ball=new T.Mesh(new T.SphereGeometry(data.ball,48,32),new T.MeshPhongMaterial({color:data.colours[i],shininess:55,specular:0x888888}));scene.add(ball);return ball
  });
  function lathe(name){
   let g=new T.Group(),test=name==='test',slice=name==='section',a=test?data.angle*Math.PI/180:slice?Math.PI:2*Math.PI,start=test?Math.PI/2-a/2:slice?Math.PI/2:0;
   let pts=(test?data.test:data.profile).map(p=>new T.Vector2(...p)).reverse();
   if(!test)pts.shift();
   g.add(new T.Mesh(new T.LatheGeometry(pts,test?90:slice?240:480,start,a),wood));
   if(test||slice)for(let angle of [start,start+a]){
    let cap=new T.Mesh(new T.ShapeGeometry(new T.Shape(pts)),cut);cap.rotation.y=angle-Math.PI/2;g.add(cap)
   }
   return g
  }
  const shapes={};
  function draw() {
    const v=modes[mode];
    display.frame(new T.Vector3(v[6],v[7],0),[v[4],v[5]],v[4]);
  }
  function position(){
   const free=mode==='plate'||mode==='top';
   $('placement').hidden=!free||!$('show').checked;
   $('deg').textContent=$('angle').value+'°';
   balls.forEach((b,i)=>{
    let t=data.tracks[i],a=free?(+$('angle').value+($('line').checked?0:(compact?[205,305,55]:[204,254,322,13,62])[i]))*Math.PI/180:0;
    b.position.set(t.radius*Math.cos(a),t.ballZ,t.radius*Math.sin(a));b.visible=$('show').checked
   });draw()
  }
  function choose(next){
   mode=next;let v=modes[mode];orbit.yaw=v[2];orbit.pitch=v[3];orbit.zoom=1;display.resetPan();
   $('title').textContent=v[0];$('note').textContent=v[1];
   document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));

   if(object)scene.remove(object);
   let key=mode==='top'?'plate':mode;object=shapes[key]??=lathe(key);scene.add(object);position()
  }
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>choose(b.dataset.mode));

  for(let id of ['line','angle','show'])$(id).oninput=position;

  return {draw, reset: ()=>{$('angle').value=0;$('line').checked=false;$('show').checked=true;choose(mode)}, start() {
    choose('plate');
  }};
}
