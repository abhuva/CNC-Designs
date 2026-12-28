function createProject({T, $, scene, display, camera, canvas, orbit}){
  const {point,angle,surface,lever,lines,slider,beam}=Puzzle;
  const F=createPhysics(Puzzle);
  const V=(...xyz)=>new T.Vector3(...xyz);
  const dark='#244b49',wood='#e4b578',cream='#f3d9ac',
    walnut='#784528',steel='#b5bbc0',brass='#d5a252';
  const gates=lines.flatMap(l=>l.cells);
  const materials=new Map(), caps=[], balls=[], drives=[];
  const group=(parent=scene,...pos)=>{
    const g=new T.Group(); parent.add(g);
    if(pos.length)g.position.set(...pos);
    return g;
  };
  const frame=group(), deck=group(), bed=group(), fixed=group(), moving=group(),
        crank=group(), under=group(), rack=group(), marbles=group(), shell=group(), keys=group(), slides=group();
  function material(color){
    if(typeof color!=='string')return color;
    if(!materials.has(color)){
      const metal=[brass,steel].includes(color);
      materials.set(color,new T.MeshStandardMaterial({color,roughness:metal ? .3 : .64,metalness:metal ? .32 : 0}));
    }
    return materials.get(color);
  }
  function mesh(parent,geo,col,x=0,y=0,z=0){
    const o=new T.Mesh(geo,material(col));o.position.set(x,y,z);parent.add(o);return o;
  }
  function texture(w,h,paint){
    const c=document.createElement('canvas');c.width=w;c.height=h;
    paint(c.getContext('2d'));
    const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
    return map;
  }
  const grain=texture(1024,512,c=>{
    c.fillStyle='#fffbf6';c.fillRect(0,0,1024,512);
    let seed=341;
    const random=()=>((seed=seed*16807%2147483647)/2147483647);
    for(let n=0;n<1500;n++){
      const y=random()*512, a=random()*8;
      c.beginPath();c.moveTo(0,y);
      for(let x=0;x<=1024;x+=16)c.lineTo(x,y+a*Math.sin(x/134+y/64)+4*Math.cos(x/70+y/18));
      c.strokeStyle='rgba(92,50,24,'+random()*.085+')';c.lineWidth=random()*1.6;c.stroke();
    }
  });
  const timber=c=>new T.MeshStandardMaterial({color:c,map:grain,roughness:.72});
  const oak=timber(wood),nut=timber(walnut),birch=timber(cream), jade=timber('#518e7b');
  function shape(w,d,r){
    const a=w/2,b=d/2;
    const s=new T.Shape();
    s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);
    s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);
    s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);
    s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
    return s;
  }
  function panel(parent,x,y,z,w,h,d,r,col,holes=[],bevel=.65){
    const s=shape(w-2*bevel,d-2*bevel,r);
    for(const [cx,cz,size,square] of holes){
      const p=new T.Path();
      if(square){
        const a=size/2;
        p.moveTo(cx-a,-cz-a);p.lineTo(cx-a,-cz+a);p.lineTo(cx+a,-cz+a);p.lineTo(cx+a,-cz-a);p.closePath();
      }else p.absarc(cx,-cz,size,0,Math.PI*2,true);
      s.holes.push(p);
    }
    const geo=new T.ExtrudeGeometry(s,{depth:h-bevel*2,bevelEnabled:bevel>0,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2,curveSegments:6});
    geo.rotateX(-Math.PI/2);geo.translate(0,-h/2+bevel,0);
    const uv=geo.attributes.uv, pos=geo.attributes.position;
    for(let i=0;i<pos.count;i++)uv.setXY(i,.5+(pos.getX(i)+.5*pos.getZ(i))/(w+d*.6),.5+(pos.getZ(i)+pos.getY(i))/(d+h));
    return mesh(parent,geo,col,x,y,z);
  }
  function post(parent,x,y,z,r,h,c){
    return mesh(parent,new T.CylinderGeometry(r,r,h,36),c,x,y,z);
  }
  function rod(parent,a,b,r,c){
    const o=mesh(parent,new T.CylinderGeometry(r,r,1,18),c);
    function ends(v,w){
      const p=V(...v),q=V(...w);
      o.position.lerpVectors(p,q,.5);o.scale.y=p.distanceTo(q);
      o.quaternion.setFromUnitVectors(V(0,1,0),q.sub(p).normalize());
    }
    ends(a,b);return ends;
  }
  function mark(parent,text,x,y,z,w,d,ink='#422f24'){
    const map=texture(512,160,c=>{
      c.textBaseline='middle';c.textAlign='center';c.font='bold 108px Segoe UI, sans-serif';
      c.fillStyle=ink;c.fillText(text,256,80,480);
    });
    const m=new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,alphaTest:.1});
    return mesh(parent,new T.PlaneGeometry(w,d).rotateX(-Math.PI/2),m,x,y,z);
  }

  // Common sheet base and straight cheeks. The rest lifts off as one board.
  const relief=[-108,-68,68,108].map(x=>[x,117-35,4]);
  const {span,holes:bores,radius,stem,bore}=beam;
  const passages=[[0,-35,bore],[0,span-35,bore]];
  panel(bed,0,4.5,35,334,9,450,4,oak,[...relief,...passages],.3);
  // A removable sole under the lever bay. Hide the skirts for inspection.
  const skirt=group(shell);
  for(const s of [-1,1])panel(skirt,s*155,-20.5,35,14,41,440,1.5,nut);
  for(const z of [-180,250])panel(skirt,0,-20.5,z,296,41,12,1,nut);
  panel(skirt,0,-43,35,324,4,440,2,oak);
  // A narrow strip of the same deck in the cutaway views.
  const section=group();
  // Cut through both bores but leave the full support over the pivot.
  const slice=new T.Shape();
  slice.moveTo(-33,24);slice.lineTo(0,24);slice.lineTo(0,bore);
  slice.absarc(0,0,bore,Math.PI/2,Math.PI*1.5,false);
  slice.lineTo(0,-77);slice.lineTo(30,-77);slice.lineTo(30,-137);
  slice.lineTo(0,-137);slice.lineTo(0,-span+bore);
  slice.absarc(0,-span,bore,Math.PI/2,Math.PI*1.5,false);
  slice.lineTo(0,-210);slice.lineTo(-33,-210);slice.closePath();
  const cut=new T.ExtrudeGeometry(slice,{depth:9,bevelEnabled:false});
  cut.rotateX(-Math.PI/2);
  mesh(section,cut,wood);
  panel(shell,-16,21,234,286,24,52,3,birch,[],1.5);
  panel(shell,0,9.1,164,244,.2,88,1,'#483426',[[0,span-164,bore]],0);
  panel(shell,0,72,113,260,39,10,1,nut);
  for(const s of [-1,1]){
    panel(shell,s*137,58,-32,12,98,174,1.5,nut);
    panel(shell,s*119,113,-27,20,48,162,2,oak);
    if(s<0)panel(shell,s*119,113,81,20,48,54,1,oak);
    for(const z of [-100,44])post(shell,s*119,137,z,2.1,1,brass);
  }
  panel(shell,-137,58,87,12,98,64,1,nut);
  panel(shell,-137,21,163.5,12,24,89,1.5,nut);
  for(const z of [-114,114]){
    panel(shell,0,114,z,258,46,10,3,nut);
    panel(shell,0,137,z,258,2,10,2,oak);
  }
  panel(shell,0,50,-114,258,82,9,2,nut);
  for(let i=0;i<4;i++){
    mark(shell,'ABCD'[i],54*(i-1.5),138.1,-114,24,10);
    mark(shell,String(i+1),-119,137.1,(i-1.5)*54,22,10);
  }
  mark(shell,'S T E P   K E Y',0,138.1,114,70,8);
  // One common plate, four guide posts and eight fixed-height sleeves.
  const holes=[],guide=[];
  for(let i=0;i<16;i++){
    const [x,z]=point(i);
    if(!Puzzle.lift(i))holes.push([x,z,10.6]);
    guide.push([x,z,Puzzle.lift(i)?23:10.6,Puzzle.lift(i)]);
  }
  // Seat the guides on the bearing bars so the return can pass along the right.
  for(const x of [-114,114])for(const z of [-81,81]){
    holes.push([x,z,3.8]);guide.push([x,z,3.8]);
    post(rack,x,65,z,3,48,walnut);post(rack,x,44,z,6,6,walnut);
    // Stop at the plate so the stroke stays the same for every pin position.
    for(const y of [48.5,81.5])post(rack,x,y,z,5.5,3,brass);
  }
  const plate=group(moving),stems=group(moving);
  moving.name='Lift plate';
  const plank=panel(plate,0,4,0,260,8,214,9,oak,holes,.32);
  const overlay=group(plate);
  const ghost=new T.MeshBasicMaterial({color:'#3a9183',transparent:true,opacity:.13,depthWrite:false});
  const invisibleDepth=new T.MeshDepthMaterial();
  invisibleDepth.visible=false;
  const outline=new T.LineSegments(new T.EdgesGeometry(plank.geometry,28),
    new T.LineBasicMaterial({color:'#356e64',transparent:true,opacity:.53}));
  outline.position.copy(plank.position);overlay.add(outline);
  for(const rot of [0,Math.PI/2]){
    const axis=group(overlay);axis.rotation.y=rot;
    const end=rot?93:116;
    for(let d=15;d<=end;d+=8)for(const side of [-1,1]){
      panel(axis,d*side,8.2,0,5,.25,1.15,.1,dark,[],0);
    }
  }
  mesh(overlay,new T.RingGeometry(9,11,48),dark,0,8.25,0).rotation.x=-Math.PI/2;
  const ram=group(moving);
  ram.name='Centre rod';
  post(ram,0,-Puzzle.postLength/2-1,0,stem,Puzzle.postLength-6,walnut);
  post(ram,0,-2,0,12,4,brass);
  post(ram,0,1-Puzzle.postLength,0,stem+.1,2,brass);
  panel(frame,0,86,0,260,6,218,6,oak,guide,.2);
  // A single milled profile, square for ordinary caps and round for live selectors.
  function capGeometry(round){
    const coords=[],uv=[],faces=[],N=64,R=15;
    function vertex(x,y,z){
      coords.push(x,y,z);uv.push(x/54+.5,z/54+.5);
    }
    vertex(0,0,0);
    for(let j=1;j<=R+1;j++)for(let k=0;k<N;k++){
      const a=k*2*Math.PI/N,x=Math.cos(a),z=Math.sin(a);
      const l=(round?round:26/Math.max(Math.abs(x),Math.abs(z)))*Math.min(j/R,1);
      const X=x*l,Z=z*l;
      vertex(X,j>R?-17:surface(X,Z),Z);
      const p=(j-1)*N+1+k,q=(j-1)*N+1+(k+1)%N;
      if(j===1)faces.push(0,q,p);
      else faces.push(p-N,q-N,p,p,q-N,q);
      if(j===R+1)faces.push(p,q,(R+1)*N+1);
    }
    vertex(0,-17,0);
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(coords,3));
    geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    geo.setIndex(faces);geo.computeVertexNormals();return geo;
  }
  const square=capGeometry(0),disc=capGeometry(25);
  // The arrow sits behind the resting marble. Its point faces downhill.
  const slope=new T.BufferGeometry(), arrow=[];
  for(const [x,z] of [[-7,-11],[0,-2],[7,-11],[2.5,-11],[2.5,-20],[-2.5,-20],[-2.5,-11]]){
    arrow.push(x,surface(x,z)+.55,z);
  }
  slope.setAttribute('position',new T.Float32BufferAttribute(arrow,3));
  slope.setIndex([0,1,2,3,4,5,3,5,6]);
  const stains=lines.map(l=>timber(l.color)),tenons=[];
  for(let i=0;i<16;i++){
    const [x,z]=point(i),lift=Puzzle.lift(i);
    const n=lines.findIndex(l=>l.cells.includes(i));
    const body=group(deck,x,0,z),base=group(deck,x,0,z);
    body.name='Top '+Puzzle.name(i);base.name='Seat '+Puzzle.name(i);
    caps.push(body);tenons.push(base);
    mesh(body,lift?square:disc,lift?jade:stains[n]);
    const ink=lift||n===0||n===2?'#fff9e4':'#321f13';
    mesh(body,slope,new T.MeshBasicMaterial({color:ink,side:T.DoubleSide}));
    // A 14 mm square tenon enters a 14.6 mm blind socket under every cap.
    panel(body,0,-20.5,0,34,7,34,2,birch,[[0,0,14.6,true]],.12);
    panel(base,0,-21,0,14,6,14,.45,nut,[],.2);
    panel(base,0,-25,0,30,2,30,2,oak,[],.25);
    clickable(body,'tile'+i);
    if(lift){
      panel(stems,x,25,z,21,30,21,2,oak);
      panel(stems,x,9,z,26,2,26,3,nut);
    }else{
      panel(fixed,x,70,z,15,56,15,6,oak,[[0,0,5.5]],.1);
      post(fixed,x,99.5,z,10,3,walnut);
    }
  }
  const palette=['#ee4935','#2a64ca','#edb82d','#96489d','#009c86','#ff8a43','#c22c69','#426266'];
  for(let n=0;n<8;n++){
    const g=group(marbles);
    const skin=new T.MeshStandardMaterial({color:palette[n],roughness:.22,metalness:.07});
    const rolling=group(g);
    g.name='Marble '+(n+1);
    mesh(rolling,new T.SphereGeometry(F.R,36,24),skin);
    // A paint stripe rotates with the sphere. The number faces the camera.
    mesh(rolling,new T.SphereGeometry(F.R+.015,36,3,0,2*Math.PI,1.30,.10),cream);
    const trace=new T.BufferGeometry();
    trace.setAttribute('position',new T.BufferAttribute(new Float32Array(3*121),3));
    trace.setDrawRange(0,0);
    const trail=new T.Line(trace,new T.LineBasicMaterial({color:palette[n],transparent:true,opacity:.85}));
    trail.frustumCulled=false;marbles.add(trail);
    const badge=group(g);
    post(badge,0,9.82,0,4.35,.42,cream);
    mark(badge,String(n+1),0,10.05,0,16,8,'#251d15');
    balls.push({g,badge,skin,rolling,trail,points:[]});
  }

  // Each finger has its own wooden runner. The two slotted ears
  // are integral with it. All four run in the same horizontal plane.
  function runner(line){
    const {cells,x,z}=line,s=Math.sign(x);
    const ears=cells.map(i=>{
      const [cx,cz]=point(i),mid=cx+s*9.05;
      return {cz,mid,l:Math.min(x-7,mid-7.5),r:Math.max(x+7,mid+7.5)};
    });
    const sh=new T.Shape();
    const pass=(X,Z)=>sh.lineTo(X,-Z);
    sh.moveTo(ears[0].l,7-ears[0].cz);
    for(const e of ears){
      pass(e.r,e.cz-7);pass(e.r,e.cz+7);pass(x+7,e.cz+7);
      if(e===ears[0])pass(x+7,ears[1].cz-7);
    }
    pass(x+7,z+10);pass(x-7,z+10);
    for(const e of ears.slice().reverse()){
      pass(x-7,e.cz+7);pass(e.l,e.cz+7);pass(e.l,e.cz-7);
      if(e===ears[1])pass(x-7,e.cz-7);
    }
    sh.closePath();
    function slot(X,Z,w,d){
      const p=new T.Path();
      p.moveTo(X-w/2,-Z-d/2);p.lineTo(X-w/2,-Z+d/2);
      p.lineTo(X+w/2,-Z+d/2);p.lineTo(X+w/2,-Z-d/2);p.closePath();
      sh.holes.push(p);
    }
    for(const e of ears)slot(e.mid,e.cz,9,5.6);
    slot(x,z,7,6.6);
    // Either end position places one hole directly below the lock pin.
    for(const delta of [-7.5,7.5]){
      const p=new T.Path();
      p.absarc(x,-117-delta,3.55,0,Math.PI*2,true);
      sh.holes.push(p);
    }
    const geo=new T.ExtrudeGeometry(sh,{depth:7,bevelEnabled:false});
    geo.rotateX(-Math.PI/2);
    const pos=geo.attributes.position,uv=geo.attributes.uv;
    for(let i=0;i<pos.count;i++)uv.setXY(i,.51+pos.getZ(i)/380,.5+pos.getX(i)/350);
    const rail=group(slides);
    mesh(rail,geo,oak,0,9.3,0);
    for(const e of ears)panel(rail,x,16.75,e.cz+10,12,.9,5,1,line.color,[],.08);
    return rail;
  }
  function clickable(obj,id){
    obj.traverse(o=>{if(o.isMesh)o.userData.key=id});
  }
  // The fixed bearings leave a clear passage between rows 2 and 3.
  for(const z of [-81,-27,27,81]){
    const centers=gates.filter(i=>point(i)[1]===z).map(i=>point(i)[0]);
    const holes=centers.map(x=>[x,0,5.5]);
    panel(fixed,0,36,z,242,10,26,3,oak,holes,.15);
  }
  for(const [n,line] of lines.entries()){
    const {x,z,cells,key}=line;
    const rail=runner(line);
    // Positive stops limit the slide before either crank can overturn.
    panel(slides,x,13,z+20.5,14,7,6,1,nut);
    panel(slides,x,13,point(cells[0])[1]-17.5,14,7,6,1,nut);
    const journals=cells.map(i=>{
      const [X,Z]=point(i),o=group(crank,X,0,Z);
      post(o,0,62,0,5,78,walnut);
      const arm=group(o);
      const r=7.5*Math.SQRT2*Math.sign(x);
      panel(arm,r/2,23,0,22,8,10,4,stains[n]);
      post(arm,r,17,0,2.4,14,brass);
      post(arm,r,27,0,2.7,1,brass);
      arm.rotation.y=line.turn*Math.PI/4;
      return o;
    });
    // The tongue enters a mortise in the runner. Two little cheeks support the axle.
    const pivot=group(keys,x,39,z);
    for(const side of [-1,1]){
      panel(slides,x+side*10.4,24,z,4,30,18,1.3,oak);
      for(const row of [104,131])panel(slides,x+side*10,14,row,5,10,12,1,nut);
    }
    rod(slides,[x-13,39,z],[x+13,39,z],2.7,brass);
    panel(pivot,0,-10,0,9,23,7,1,nut);
    panel(pivot,0,-23,0,5.6,10,4.4,1,nut,[],.35);
    panel(pivot,0,1.4,0,15,4,16,2,oak);
    const top=group(pivot,0,4.6,0);
    top.rotation.y=Math.sign(x)*.105;
    panel(top,0,2.8,0,29,10,53,2,stains[n],[],.9);
    mark(top,key.toUpperCase(),0,8,0,37,14,n===3?'#3e2b1d':'#fff6dc');
    for(let dot=0;dot<(n===0||n===3?2:1);dot++){
      post(top,(dot-((n===0||n===3) ? .5 : 0))*5.2,7.95,14,1.42,.8,cream);
    }
    clickable(top,key);
    drives.push(value=>{
      const {dz,angle,spin}=slider(n,value);
      rail.position.z=dz;pivot.rotation.x=angle;
      journals.forEach(o=>o.rotation.y=spin);
    });
  }
  // One laminated lever with open ends for two rollers. Both stems have flat
  // ends and run vertically. The clearance holes do not act as extra guides.
  const hinge=group(under),rocker=group(hinge),pin=group(under);
  pin.name='Fulcrum';
  const mid=bores[1],length=span*Puzzle.scale;
  const axleHoles=bores.map(p=>[0,p*Puzzle.scale-length/2,3.35]);
  const cheekHoles=bores.map(p=>[Puzzle.seat(p)+15,p-mid,3.35]);
  for(const s of [-1,1]){
    const cheek=panel(under,s*22,-15,mid,30,10,50,2,oak,cheekHoles,.22);
    cheek.rotation.z=Math.PI/2;
    const side=panel(rocker,s*12,0,length/2,12,6,length+14,4,nut,
      [...axleHoles,[0,-length/2,2.4],[0,length/2,2.4]],.18);
    side.rotation.z=Math.PI/2;
  }
  panel(rocker,0,0,length/2,12,18,length-36,1,nut,axleHoles,.18).rotation.z=Math.PI/2;
  rod(pin,[-29,0,0],[29,0,0],3,steel);
  rod(pin,[27.3,0,0],[30,0,0],5.5,brass);
  for(const z of [0,length]){
    const wheel=post(rocker,0,0,z,radius,15,brass);
    wheel.rotation.z=Math.PI/2;
    wheel.name=z?'Thumb roller':'Lift roller';
    rod(rocker,[-15.6,0,z],[15.6,0,z],2,steel);
  }
  const lock=group(),space=group();
  for(const s of [-1,1]){
    // The longer pins pass through the strips into relief holes in the base.
    panel(lock,s*49,-2,149,6,5,72,1,nut,[[0,-2,2]],.2);
    panel(lock,s*41,-2,181,16,5,8,1,nut);
    panel(lock,s*36,3,181,6,6,8,1,nut);
    panel(lock,s*80,-2,117,68,6,9,2,oak);
    for(const x of [68,108])post(lock,s*x,-13.4,117,2.5,16.8,brass);
    panel(lock,s*49,-8.5,147,8,8,11,1,nut,[[0,0,2]],.2);
    post(slides,s*49,28,147,1.6,38,brass);
  }
  const push=group();
  push.name='Thumb rod';
  post(push,0,1-Puzzle.keyLength/2,0,stem,Puzzle.keyLength-2,walnut);
  post(push,0,1-Puzzle.keyLength,0,stem+.1,2,brass);
  space.name='Step bar';
  panel(space,0,5,0,90,10,35,2,birch,[],.9);
  mark(space,'S T E P',0,10.35,0,39,12);
  clickable(space,'step');
  let fulcrum=mid;
  function liftPose(h){
    const {a,py,base,bar}=lever(h,fulcrum);
    moving.position.y=base;
    hinge.position.set(0,py,fulcrum);
    pin.position.copy(hinge.position);
    rocker.position.z=-fulcrum*Puzzle.scale;
    hinge.rotation.x=a;
    lock.position.y=bar-6;
    space.position.set(0,bar,span);
    push.position.copy(space.position);
  }


  // A single exit outside D4 leaves all sixteen tops available.
  const chute=group(),counter=group(),wheels=[];
  const rim='#147364';
  for(const z of [65,97])panel(fixed,117,100,z,14,22,10,2,oak);
  panel(chute,135,115,81,54,8,50,5,nut,[[8,0,13.2]],.25);
  panel(chute,135,119.5,81,54,1,50,5,rim,[[8,0,13.2]],.08);
  const lip=mesh(chute,new T.RingGeometry(13.4,17.2,64),brass,143,120.15,81);
  lip.rotation.x=-Math.PI/2;
  for(const z of [58,104])panel(chute,135,125,z,54,11,4,1,oak);
  panel(chute,161,125,81,4,11,43,1,oak);
  mark(chute,'GOAL',143,131,104,35,6,cream);
  const tube=group(chute,143,(111+F.tubeBottom)/2,81);
  const glass=new T.MeshStandardMaterial({color:'#78bfac',transparent:true,opacity:.23,side:T.DoubleSide,depthWrite:false});
  mesh(tube,new T.CylinderGeometry(F.hole,F.hole,111-F.tubeBottom,48,1,true),glass);
  const track=group(chute,143,43,81);
  track.rotation.x=Math.atan(.11);
  panel(track,0,-3,79,36,6,192,3,nut);
  for(const x of [-16,16])panel(track,x,10,79,4,20,192,1,oak);
  for(const z of [-15,175])panel(track,0,10,z,30,20,4,1,oak);
  for(const z of [69,236])panel(chute,143,z===69?24.5:15, z,30,z===69?31:12,7,1,nut);
  const cover=panel(track,0,24,55,31,2,64,1,birch);
  const coverLabel=mark(track,'RETURN',0,25.2,55,36,8);
  // Ten-tooth wheels turn in detents. The front notch reads the selected digit.
  panel(counter,0,107,-153,144,16,68,4,nut);
  for(const x of [-61,61])panel(counter,x,54,-153,14,90,52,2,oak);
  for(const x of [-31,31]){
    const disc=group(counter,x,119,-153);
    disc.name=x>0?'Units':'Tens';wheels.push(disc);
    const shape=new T.Shape();
    for(let i=0;i<40;i++){
      const r=i%4<2?27:23,a=i*Math.PI/20;
      if(i===0)shape.moveTo(r,0);else shape.lineTo(r*Math.cos(a),r*Math.sin(a));
    }
    shape.closePath();
    const gear=new T.ExtrudeGeometry(shape,{depth:6,bevelThickness:.45,bevelSize:.45,bevelSegments:2});
    gear.rotateX(-Math.PI/2);
    mesh(disc,gear,oak,0,-3,0);
    post(disc,0,3.8,0,22.6,1.4,dark);
    post(disc,0,4.7,0,10,1.4,nut);
    post(counter,x,121,-153,3,12,brass);
    for(let i=0;i<10;i++){
      const digit=group(disc);digit.rotation.y=-i*Math.PI/5;
      mark(digit,String(i),0,4.75,16,22,10,cream);
    }
    const pointer=mesh(counter,new T.ConeGeometry(4,8,3),brass,x,126,-128);
    pointer.rotation.x=-Math.PI/2;
  }
  const P=Puzzle, {cards,arrows}=P;
  const settings={
    whole:[.105,1.14,'The green squares lift together. Each coloured pair turns at a fixed height.'],
    joint:[.55,.18,'A3 and B3 with the caps raised. Orbit underneath to see the square sockets. Set up lets you turn any cap.'],
    slides:[.06,1.08,'The four strips each turn two shafts. Hold the lift up to see the lock pins.'],
    centre:[1.08,.32,'One lever under the selectors raises all eight stems by 22 mm. The cutaway shows both rods.'],
    drain:[.58,.65,'Watch the drop, rebound and queue. The lid is hidden in this view but still collides.'],
    count:[.25,1.12,'Read the digits at the brass pointers. Each completed press advances the right wheel. The left advances on 9 to 0.']
  };
  let id=0,mode='whole',job=0,custom=null,world;
  let home=[],at=[],draft=false,tool='turn',saved=null,frozen=false;
  let raf=0,last=0,credit=0;
  const history=[];
  const card=()=>cards[id]||custom;
  const bank=()=>world.balls.filter(a=>a.home).length;
  const won=()=>!draft&&bank()===world.balls.length;
  const quiet=()=>world.quiet>=90&&!world.motor;
  function resetTrails(){
    for(const b of balls)b.points.length=0;
  }
  function sampleTrails(){
    world.balls.forEach(({x,y,z},i)=>{
      const points=balls[i].points;
      points.push([x,y,z]);
      if(points.length>121)points.shift();
    });
  }
  function pose(){
    const {h,keys:v}=world;
    liftPose(h);
    drives.forEach((drive,n)=>drive(v[n]));
    caps.forEach((top,i)=>{
      const seat=tenons[i],n=lines.findIndex(l=>l.cells.includes(i));
      seat.position.y=P.level(i,h);
      seat.rotation.y=n<0?0:-Math.PI/2*v[n];
      top.position.y=seat.position.y+(mode==='joint'?42:0);
      top.rotation.y=angle(home[i])+seat.rotation.y;
      top.visible=seat.visible=mode==='whole'||(mode==='joint'&&(i===8||i===9))||
        (mode==='drain'&&i===15)||(mode==='slides'&&n>=0);
    });
    balls.forEach(({g,rolling,trail,points},n)=>{
      const a=world.balls[n];
      g.visible=!!a;
      trail.visible=!!a&&!draft&&$('trails').checked;
      if(!a)return;
      g.position.set(a.x,a.y,a.z);
      g.userData.cell=at[n];
      rolling.quaternion.fromArray(a.q);
      if(trail.visible){
        const pos=trail.geometry.attributes.position;
        points.forEach(([x,y,z],i)=>pos.setXYZ(i,x,y,z));
        pos.needsUpdate=true;
        trail.geometry.setDrawRange(0,points.length);
      }
    });
    const teeth=P.teeth(world.count,world.index);
    wheels.forEach((wheel,n)=>wheel.rotation.y=teeth[n]*Math.PI/5);
  }
  function draw(){
    for(const {badge} of balls)badge.rotation.set(Math.PI/2-orbit.pitch,orbit.yaw,0,'YXZ');
    const [x,y,z,w,d,h]={
      whole:[0,59,25,364,478,212],joint:[-54,128,27,122,66,103],
      slides:[0,45,38,298,358,163],centre:[0,20,56,292,336,144],
      drain:[123,74,151,154,239,152],count:[0,119,-153,154,82,52]
    }[mode];
    const c=Math.abs(Math.cos(orbit.yaw)),s=Math.abs(Math.sin(orbit.yaw));
    const a=(mode==='whole'||mode==='slides') ? .8 : 1;
    display.frame(V(x,y,z),[w*c+d*s*a,h*Math.abs(Math.cos(orbit.pitch))+
      (w*s*a+d*c)*Math.abs(Math.sin(orbit.pitch))],Math.max(w,d)*1.64);
  }

  function view(name){
    if(job)return;
    mode=name;
    const [yaw,pitch,info]=settings[name];
    Object.assign(orbit,{yaw,pitch,zoom:1});display.resetPan();
    for(const key in settings)$(key).setAttribute('aria-pressed',String(name===key));
    $('why').textContent=info;
    const whole=name==='whole',centre=name==='centre',links=name==='slides';
    shell.visible=frame.visible=bed.visible=rack.visible=fixed.visible=whole;
    for(const g of [keys,slides,crank,lock])g.visible=whole||links;
    space.visible=push.visible=whole||centre||links;
    moving.visible=whole||centre;
    stems.visible=whole;
    under.visible=whole||centre;section.visible=centre;
    overlay.visible=centre;
    plank.material=centre?ghost:oak;
    plank.customDepthMaterial=centre?invisibleDepth:undefined;
    counter.visible=whole||name==='count';chute.visible=whole||name==='drain';
    cover.visible=whole;coverLabel.visible=whole;
    marbles.visible=whole||name==='drain';
    pose();draw();
  }
  function editMap(){
    $('turn').setAttribute('aria-pressed',String(tool==='turn'));
    $('place').setAttribute('aria-pressed',String(tool==='place'));
    home.forEach((d,i)=>{
      const b=$('cell'+i),n=at.indexOf(i);
      b.replaceChildren();
      const label=document.createElement('small');label.textContent=P.name(i);b.append(label,arrows[d]);
      if(n>=0){const badge=document.createElement('span');badge.textContent=n+1;b.append(badge)}
      b.disabled=!!job;
      b.setAttribute('aria-label',P.name(i)+' '+['north','east','south','west'][d]+(n<0?'':' marble '+(n+1)));
    });
  }
  function readouts(){
    $('clock').textContent=world.seconds.toFixed(2)+' s';
    $('hits').textContent='Ball impacts · '+world.impacts;
    const fastest=Math.max(0,...world.balls.map(a=>Math.hypot(a.vx,a.vy,a.vz)));
    $('velocity').textContent='Max · '+Math.round(fastest)+' mm/s';
    $('score').textContent=String(world.count).padStart(2,'0');
    $('bank').textContent=bank()+' / '+at.length+' home';
  }
  function sync(note=''){
    const busy=!!world.motor,held=world.held;
    $('playPanel').hidden=draft;$('edit').hidden=!draft;
    $('book').hidden=draft;$('settings').hidden=draft;
    $('controls').hidden=draft;$('won').hidden=!won();
    $('cards').disabled=draft;
    $('gear').disabled=busy||held||draft;
    $('pause').disabled=busy||held;
    $('step').disabled=busy;
    $('step').querySelector('b').textContent=held?'Lower':$('pause').checked?'Raise':'Step';
    $('freeze').textContent=frozen?'Resume':'Pause';
    $('freeze').setAttribute('aria-pressed',String(frozen));
    $('undo').disabled=!history.length||busy||held;
    $('setup').disabled=busy||held;
    for(const key of ['turn','place','test','cancel',...Object.keys(settings)])$(key).disabled=!!job;
    $('test').disabled=!!job||!at.length;
    lines.forEach(({key},i)=>{
      const on=world.keys[i]>.5;
      $(key).setAttribute('aria-pressed',String(on));
      $(key).querySelector('span').textContent=on?'On':'Off';
      $(key).disabled=busy||held;
    });
    readouts();
    if(won()){
      $('result').textContent='All marbles through in '+world.count+' presses.';
      $('next').textContent=id<cards.length-1?'Next layout':'Play again';
    }
    if(draft){
      editMap();
      note=note||(tool==='turn'?'Tap any cap to turn it clockwise.':'Tap any top to place or remove a marble. Up to eight.');
    }else if(frozen)note='Paused. Advance 1/60 s or resume the simulation.';
    else if(busy)note=world.motor.key==='step'?'Driving the lift…':'Turning the pair…';
    else if(held)note='Lift held up. Marbles can still roll. Press Lower to return.';
    else if(!note){
      if(won())note='Watch the marbles in the return lane.';
      else if(world.balls.some(a=>a.y<0))note='A marble left the case. Undo or restart to recover it.';
      else note=world.count?'Step again or change a pair. The marbles keep their momentum.':
        'Press Step or Space. D, F, J and K turn the coloured pairs.';
    }
    $('status').textContent=note;
  }
  function stop(){
    cancelAnimationFrame(raf);raf=last=credit=0;
  }
  function schedule(){
    if(!raf&&!draft&&!frozen&&!quiet()){
      last=performance.now();
      raf=requestAnimationFrame(run);
    }
  }
  function advance(n){
    const motor=world.motor,previous=bank(),rest=quiet();
    for(let i=0;i<n;i++){
      F.advance(world);
      if(Math.round(world.seconds*F.hz)%10===0)sampleTrails();
      if(quiet()&&!frozen)break;
    }
    pose();draw();
    if(motor!==world.motor||bank()!==previous||quiet()!==rest)sync();
    else readouts();
  }
  function run(now){
    raf=0;
    // Keep the solver step fixed. Slow playback under load instead of skipping
    // contacts or integrating a large frame after a tab has been hidden.
    credit+=Math.min(.10,Math.max(0,(now-last)/1000))*F.hz*Number($('speed').value);
    const n=Math.floor(credit);credit-=n;
    last=now;
    if(n)advance(n);
    if(!draft&&!frozen&&!quiet())raf=requestAnimationFrame(run);
  }
  function preset(){
    const m=F.presets[$('material').value];
    for(const key of ['mu','roll','bounce']){
      $(key).value=m[key];$(key+'Out').textContent=$(key).value;
    }
    for(const {skin} of balls){
      skin.metalness=$('material').value==='steel' ? .52 : .07;
      skin.roughness=$('material').value==='steel' ? .30 : .18;
    }
  }
  function setMaterial(){
    Object.assign(world.material,F.presets[$('material').value]);
    for(const key of ['mu','roll','bounce']){
      world.material[key]=Number($(key).value);
      $(key+'Out').textContent=$(key).value;
    }
    world.quiet=0;
  }
  function loadBalls(){
    world=F.create(home,at);
    setMaterial();resetTrails();sampleTrails();
  }
  function restart(){
    stop();draft=false;frozen=false;history.length=0;
    home=card().home.slice();at=card().balls.slice();loadBalls();
    $('book').href='Handbook.html'+(id===cards.length?'#'+P.encode(custom):'');
    $('book').textContent=id===cards.length?'Print my layout ↗':'Layout cards and paper routes ↗';
    $('cards').value=String(id);sync();pose();draw();schedule();
  }
  function press(key){
    if(draft||world.motor||$(key).disabled)return;
    if(key==='step'&&!world.held)history.push(structuredClone(world));
    F.actuate(world,key,Number($('drive').value),$('pause').checked);
    sync();schedule();
  }
  function editCell(i){
    if(!draft||job)return;
    if(tool==='place'){
      if(!at.includes(i)&&at.length>=8){sync('Remove a marble first. The tray holds eight.');return}
      at=at.includes(i)?at.filter(j=>j!==i):at.concat(i);
      loadBalls();pose();draw();sync();return;
    }
    const top=caps[i],y=top.position.y,a=top.rotation.y,start=performance.now();
    const duration=matchMedia('(prefers-reduced-motion: reduce)').matches?0:680;
    function turn(now){
      const p=duration?P.clamp((now-start)/duration):1;
      top.position.y=y+52*(P.ease(p/.28)-P.ease((p-.72)/.28));
      top.rotation.y=a-Math.PI/2*P.ease((p-.28)/.44);
      balls.forEach(({g})=>{if(g.userData.cell===i)g.visible=false});
      if(p<1)job=requestAnimationFrame(turn);
      else{job=0;home[i]=(home[i]+1)%4;loadBalls();pose();sync()}
      draw();
    }
    job=requestAnimationFrame(turn);sync('Turning '+P.name(i)+'…');
  }
  const ray=new T.Raycaster();
  function pick(e){
    const b=canvas.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((e.clientX-b.left)*2/b.width-1,1-(e.clientY-b.top)*2/b.height),camera);
    const candidates=[];
    scene.traverseVisible(o=>{if(o.isMesh)candidates.push(o)});
    const hit=ray.intersectObjects(candidates,false)[0]?.object;
    if(!hit)return;
    const k=hit.userData.key;
    if(draft){
      if(k?.startsWith('tile'))return k;
      for(let o=hit;o;o=o.parent)if(o.userData.cell!=null)return 'tile'+o.userData.cell;
    }else if(k&&!k.startsWith('tile'))return k;
  }
  function start(){
    const focus=()=>canvas.focus({preventScroll:true});
    const hash=location.hash.slice(1);
    for(const [key,m] of Object.entries(F.presets))$('material').add(new Option(m.title,key));
    preset();
    $('material').onchange=()=>{preset();setMaterial();draw();schedule();focus()};
    for(const k of ['mu','roll','bounce'])$(k).oninput=()=>{setMaterial();schedule()};
    $('drive').onchange=focus;
    $('trails').onchange=()=>{pose();draw();focus()};
    $('freeze').onclick=()=>{
      frozen=!frozen;
      if(frozen)stop();else schedule();
      sync();focus();
    };
    $('frameStep').onclick=()=>{
      stop();frozen=true;advance(F.hz/60);sync();focus();
    };
    cards.forEach((card,i)=>$('cards').add(new Option((i+1)+' · '+card.title,i)));
    if(/^p[1-6]$/.test(hash))id=Number(hash[1])-1;
    custom=P.decode(hash);
    if(custom){id=cards.length;$('cards').add(new Option(custom.title,id))}
    $('cards').onchange=()=>{id=Number($('cards').value);restart();view('whole');canvas.focus({preventScroll:true})};
    $('next').onclick=()=>{if(id<cards.length-1)id++;restart();view('whole');focus()};
    for(let i=0;i<16;i++){
      const b=document.createElement('button');b.id='cell'+i;
      const n=lines.findIndex(l=>l.cells.includes(i));
      if(n>=0){b.style.background=['#735690','#b44c2d','#32678a','#e7ad45'][n];b.style.borderRadius='50%';if(n===3)b.style.color='#36220e'}
      b.onclick=()=>editCell(i);$('map').append(b);
    }
    $('setup').onclick=()=>{
      stop();saved={home,at,world,mode};
      draft=true;home=card().home.slice();at=card().balls.slice();loadBalls();
      tool='turn';view('whole');sync();
    };
    $('cancel').onclick=()=>{
      draft=false;({home,at,world}=saved);
      resetTrails();view(saved.mode);sync();schedule();focus();
    };
    for(const k of ['turn','place'])$(k).onclick=()=>{tool=k;sync()};
    $('test').onclick=()=>{
      if(!custom)$('cards').add(new Option('My layout',cards.length));
      custom={home:home.slice(),balls:at.slice()};id=cards.length;restart();view('whole');canvas.focus({preventScroll:true});
    };
    $('undo').onclick=()=>{
      if(draft||world.motor||world.held||!history.length)return;
      stop();world=history.pop();resetTrails();setMaterial();
      pose();sync('Restored the state before the press.');draw();schedule();focus();
    };
    const ids=lines.map(l=>l.key);
    for(const key of [...ids,'step'])$(key).onclick=()=>{canvas.focus({preventScroll:true});press(key)};
    for(const key in settings)$(key).onclick=()=>view(key);
    $('new').onclick=()=>{restart();canvas.focus({preventScroll:true})};
    $('pause').onchange=()=>{sync();focus()};
    $('gear').onchange=()=>{fulcrum=Number($('gear').value);pose();draw();focus()};
    $('speed').oninput=()=>$('rate').textContent=$('speed').value+'×';$('speed').oninput();
    document.addEventListener('keydown',e=>{
      if(draft||e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='SELECT')return;
      const k=e.key.toLowerCase();
      if(k===' '&&['BUTTON','INPUT','A'].includes(e.target.tagName))return;
      if(k===' '||ids.includes(k)){
        e.preventDefault();if(!e.repeat){canvas.focus({preventScroll:true});press(k===' '?'step':k)}
      }
    });
    restart();view(Object.hasOwn(settings,hash)?hash:'whole');
  }
  return {start,draw,reset:()=>view(mode),actions:{
    tap:e=>{
      const key=pick(e);
      if(key?.startsWith('tile'))editCell(+key.slice(4));
      else if(key){canvas.focus({preventScroll:true});press(key)}
    },
    hover:e=>{const key=pick(e);return !!key&&!job&&(draft||!$(key).disabled)}
  }};
}
