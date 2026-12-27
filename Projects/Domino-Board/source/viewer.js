function createProject({T, $, data, scene, display, orbit}) {
  const mats={Rubber:0x263336,Hub:0xac652b,Birch:0xe6bf8c,Edge:0xb98451,Teal:0x159c98,Amber:0xf7a427,Lake:0x336dac};
  for(let k in mats)mats[k]=new T.MeshStandardMaterial({color:mats[k],roughness:.65,side:T.DoubleSide,shadowSide:T.BackSide});
  const shapes={};
  for(const [key,[v,f]] of Object.entries(data.meshes)){
   const g=new T.BufferGeometry(),ends=[],sides=[];
   for(let tri of f){
    const z=tri.map(i=>v[i][2]);
    (Math.max(...z)-Math.min(...z)>.01?sides:ends).push(...tri)
   }
   g.setAttribute('position',new T.Float32BufferAttribute(v.flat(),3));g.setIndex(ends.concat(sides));g.addGroup(0,ends.length,0);g.addGroup(ends.length,sides.length,1);
   const geom=g.toNonIndexed();geom.computeVertexNormals();
   if(key==='Ring'){g.computeVertexNormals();shapes[key]=[g,null]}else shapes[key]=[geom,new T.EdgesGeometry(g,23)]
  }
  const lineMat=new T.LineBasicMaterial({color:0x412a19,transparent:true,opacity:.27});
  let group,mode,cut=false,focus,width,items=[],running=false,dir=1,now=0;
  function redraw() {
    const ratio=mode==='joint'?1.15:mode==='detail'?1.14:mode==='trial'?.48:mode==='apart'?.59:.76;
    display.frame(focus,[width,width*ratio],width);
  }
  function reset(){
   display.resetPan();
   [orbit.yaw,orbit.pitch,orbit.zoom]=mode==='detail'?[-1,.32,1]:mode==='trial'?[-.38,.37,1]:[-.64,.63,1];
   focus=mode==='detail'?new T.Vector3(14,57,112):new T.Vector3(480,0,84);width=mode==='detail'?262:mode==='trial'?1080:1290;
   if(mode==='joint'){orbit.yaw=-1.05;orbit.pitch=.36;focus=new T.Vector3(45,-275,48);width=142}
   if(mode==='bottom'){orbit.yaw=-.36;orbit.pitch=1.27;focus=new T.Vector3(480,0,-13);width=1200}
   if(mode==='apart'){orbit.yaw=-.35;orbit.pitch=.42;focus=new T.Vector3(480,0,120);width=1260}
   redraw()
  }
  function pause(){running=false;$('go').textContent='Play'}
  function load(m){
   pause();mode=m;cut=false;items=[];if(group)scene.remove(group);group=new T.Group();scene.add(group);
   for(let k of ['trial','board','detail','joint','bottom','apart'])$(k).classList.toggle('on',m===k);
   for(let k of ['pos','go'])$(k).disabled=['detail','bottom','joint'].includes(m);
   $('cut').textContent=m==='detail'?'Hide cap':'Hide near rail';$('pos').value=m==='board'?500:m==='apart'?0:1000;dir=m==='trial'?-1:1;
   $('cut').textContent=m==='joint'?'Remove ring':m==='bottom'?'Hide border':$('cut').textContent;
   $('cut').disabled=m==='apart';
   $('pos').setAttribute('aria-label',m==='apart'?'Disassembly stage':'Wave position');
   $('status').textContent=m==='apart'?'Exploded sequence. Stretch the rings by hand to clear each lip. The model omits elastic deformation.':
   (m==='joint'||m==='bottom')?'The dark loops show seated O-rings. Confirm actual retention on the test piece.':'The slider follows contact geometry. Speed is illustrative. Friction and push force remain untested.';

   for(const [name,key,color,matrix] of data[m==='apart'?'trial':m]){
    let node=new T.Mesh(shapes[key][0],[mats[color],key==='Ring'?mats[color]:mats.Edge]);
    node.matrixAutoUpdate=false;node.matrix.set(...matrix.flat());group.add(node);
    if(key!=='Ring')node.add(new T.LineSegments(shapes[key][1],lineMat));
    let move=null;
    if(m!=='detail'&&key==='Card'){let t=Math.atan2(matrix[0][1],matrix[2][1]);move=[Math.round((matrix[0][3]+3*Math.cos(t)-66)/92),t,Math.round(matrix[1][3]/114)]}
    if(m!=='detail'&&key==='Disc'){
     const t=Math.atan2(-matrix[2][0],matrix[0][0]);
     move=[Math.round((matrix[0][3]-66)/92),t,Math.round((matrix[1][3]-data.width/2)/114)]
    }
    const near=m==='joint'?key==='Ring':m==='bottom'?key.includes('Border'):m==='detail'?key==='UpperCut':(key==='Rail'||key==='Cap')&&matrix[1][3]<(m==='board'?-228:0);
    items.push({node,key,move,near,base:node.matrix.clone()})
   }
   $('note').textContent=({joint:'One ring holds both halves of a 60 mm through-tenon. Remove it here to inspect both R2 seats.',bottom:'36 rings underneath. The 18 mm border leaves 6 mm of nominal clearance below the wooden tips.',apart:'Lift the frame as one assembly.',board:'600 × 960   ·   Five independent lanes. The slider drives the blue centre lane.',trial:'144 × 960   ·   Ten cards at 92 mm spacing. Hide the near rail for a side view.',detail:'Exploded pivot   ·   One plain Ø'+data.od+' disc fits each 6 × '+data.ear+' ear and turns in a Ø'+data.bore+' split hole.'})[m];
   reset();update()
  }
  function update(){
   const u=Number($('pos').value)/1000,q=u*9,r=Math.hypot(150,3),phi=Math.atan2(3,150),c=Math.asin(46/r)-phi,e=Math.atan2(29,55)-Math.asin(3/Math.hypot(29,55)),i=Math.min(9,Math.floor(q+.5)),a=i?i-.5:0,b=i===9?9:i+.5;
   const near=t=>t+Math.asin((92*Math.cos(t)-3)/r)-phi;
   let angles=[(i?-c:-e)*(b-q)/(b-a)+(i===9?e:c)*(q-a)/(b-a)];
   for(let j=0;j<i;j++)angles.unshift(near(angles[0]));
   while(angles.length<10)angles.push(-near(-angles[angles.length-1]));
   if(mode==='apart'){
    const part=n=>Math.min(1,Math.max(0,5*u-n));
    $('note').textContent=['1   Support the board and remove the underside rings.','2   Lift the entire frame clear of the base.','3   Remove the rings on the two end panels.','4   Slide both ends off the rail tenons.','5   Lift off the caps to release the cards.'][Math.min(4,Math.floor(5*u))];
    for(const {node,key,base} of items){
     const ring=key==='Ring',under=ring&&base.elements[14]<0;
     let dx=0,dz=0;
     if(under)dz=-52*part(0);
     else if(!key.includes('Border')&&!key.startsWith('Base')){
      dz=78*part(1);
      if(ring||key.startsWith('Stop'))dx=(base.elements[12]<480?-1:1)*(ring?99*part(2):57*part(3));
      if(key==='Cap')dz+=118*part(4)
     }
     node.matrix.makeTranslation(dx,0,dz).multiply(base);node.matrixWorldNeedsUpdate=true
    }
    $('read').textContent=Math.round(100*u)+'%';redraw();return
   }
   for(const {node,move,near,base} of items){
    node.visible=!(near&&cut);
    if(!move||move[2]!==0)continue;
    const [k,t]=move,x=66+k*92;
    node.matrix.makeTranslation(x,0,52).multiply(new T.Matrix4().makeRotationY(angles[k]-t)).multiply(new T.Matrix4().makeTranslation(-x,0,-52)).multiply(base);node.matrixWorldNeedsUpdate=true
   }
   $('read').textContent=['detail','bottom','joint'].includes(mode)?'':Math.round(100*u)+'%';redraw()
  }
  for(let id of ['board','trial','detail','joint','bottom','apart'])$(id).onclick=()=>load(id);
  $('cut').onclick=()=>{cut=!cut;$('cut').textContent=mode==='joint'?(cut?'Fit ring':'Remove ring'):mode==='bottom'?(cut?'Show border':'Hide border'):(cut?'Show':'Hide')+(mode==='detail'?' cap':' near rail');update()};
  $('pos').oninput=()=>{pause();update()};
  function tick(t){if(!running)return;let v=Number($('pos').value)+dir*(t-now)/(mode==='apart'?10:4);now=t;if(v<=0||v>=1000){dir*=-1;pause()}$('pos').value=v;update();if(running)requestAnimationFrame(tick)}
  $('go').onclick=()=>{if(running)return pause();if(+$('pos').value===1000)dir=-1;if(+$('pos').value===0)dir=1;running=true;$('go').textContent='Pause';now=performance.now();requestAnimationFrame(tick)};

  return {draw: redraw, reset, start: () => load('board')};
}
