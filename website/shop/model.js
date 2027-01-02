// The shop mounts the same perspective stage, lights and gestures as the sketchbook.
function collectionModel({T,$,scene,display,orbit,renderer,camera,data,canvas}) {
  const root=new T.Group();
  scene.add(root);
  const wood=createPlywood(T,data,draw);
  const shapes=new Map(),finishes=new Map(),paints=new Map();
  const coating=o=>{
    const tint=o.coat==='oil'?'#dca473':o.coat==='clear'?'#f4cd99':o.coat==='spray'?shades.Sage:shades[o.shade];
    if(!finishes.has(tint)){
      const m=wood.material();
      m.color.set(tint);
      m.roughness=o.coat==='oil'?.9:.66;
      // Preserve the veneer and laminated edges on the transparent finishes.
      if(o.coat==='oil'||o.coat==='clear'){
        const compile=m.onBeforeCompile;
        m.onBeforeCompile=s=>{
          compile(s);
          s.fragmentShader=s.fragmentShader.replace('diffuseColor.rgb *= .86 + .18*wood.r;',
            'diffuseColor.rgb *= vec3(.52) + wood*vec3(.62,.85,1.30);');
        };
        m.customProgramCacheKey=()=>'transparent-coat';
      }
      finishes.set(tint,m);
    }
    return finishes.get(tint);
  };
  function paint(c,metal=0){
    if(!paints.has(c))paints.set(c,new T.MeshStandardMaterial({color:c,roughness:metal?.36:.52,metalness:metal,side:T.DoubleSide}));
    return paints.get(c);
  }
  const rubber=paint(0x333237),metal=paint(0xb7c0cd,.4),dark=paint(0x393e51,.34);
  const hardware={Rubber:rubber,Steel:metal,Bar:dark,Amber:paint(0xf47119)};
  const ball=new T.SphereGeometry(40,64,40),box=new T.BoxGeometry();
  const cords=createCordPair(T,data,draw);
  function join(length,centre){
    if(!length)return;
    cords.place(length,centre);
    root.add(cords.root);
  }
  function buffer(s,Type){return new Type(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)}
  function geo(kind,key){
    const id=kind+key;
    if(!shapes.has(id)){
      const [v,f]=data[kind].meshes[key];
      let g=new T.BufferGeometry();
      g.setAttribute('position',new T.BufferAttribute(buffer(v,Float32Array),3));
      g.setIndex(new T.BufferAttribute(buffer(f,Uint16Array),1));
      // Keep every saw-cut face separate. Sharing vertices blends the lighting
      // between the horizontal sheets and vertical walls, suggesting a fillet.
      if(key!=='Bob')g=g.toNonIndexed();
      g.computeVertexNormals();g.computeBoundingBox();shapes.set(id,g);
    }
    return shapes.get(id);
  }
  let layout=[],mode='whole',clock=0,playing=false,stamp=0,raf=0,animations=[];
  const home=()=>document.body.dataset.view==='home';
  function position(mesh,m){mesh.applyMatrix4(new T.Matrix4().set(...m.flat()));return mesh}
  const ease=(t,period)=>1-Math.abs(t/period%2-1);
  const foot=new T.LatheGeometry([[0,-4],[5,-4],[5,-7.5],[11,-7.5],[12.5,7.5],[0,7.5]]
    .map(p=>new T.Vector2(...p)),48).rotateX(Math.PI/2);
  const screw=new T.CylinderGeometry(3.5,3.5,1,24).rotateX(Math.PI/2);
  function markedShape(item,plain){
    return item.mark==='engraved'?(item.smooth?'optcut':'optsquareCut'):plain;
  }
  function applyMark(mesh,item){
    if(item.mark!=='paint'&&item.mark!=='laser')return;
    const inks=isBoard(item)?[0x170950,0xff6800]:[0x211856,0xfa6b24,0x211856];
    inks.forEach((colour,i)=>{
      const ink=new T.Mesh(geo(item.kind,'ink'+i),paint(item.mark==='laser'?0x754028:colour));
      ink.name='mark';
      mesh.add(ink);
    });
  }
  function board(b,item){
    const d=data.board;
    const third=item.support==='plywood';
    const lowerProfile=geo('board','Middle');
    const thickness=lowerProfile.boundingBox.max.z;
    // Keep v2's upper two sheets together. Replace the lowest sheet with
    // screw-on feet in the entry version. The table is at Z = -2.75 mm.
    b.position.z=(third?0:15-thickness)-2.75;
    const finish=coating(item);
    for(const [key,pose] of d.parts){
      const shape=key==='Top'?markedShape(item,item.smooth?'Top':'optsquare'):key;
      const sheet=new T.Mesh(geo('board',shape),finish);
      sheet.name=key==='Middle'?'Bottom':key;
      position(sheet,pose);
      if(key==='Top')applyMark(sheet,item);
      if(!third&&key.startsWith('rod')){
        sheet.scale.z*=2/3;
        sheet.position.z+=thickness/2;
      }
      b.add(sheet);
    }
    if(third){
      // The second copy of the lower profile keeps all five pockets open.
      const lower=new T.Mesh(lowerProfile,finish);
      lower.name='Third layer';
      b.add(lower);
    }else for(const [x,y] of d.feet){
      const pad=new T.Mesh(foot,rubber),head=new T.Mesh(screw,metal);
      pad.name='Foot';pad.position.set(x,y,thickness-7.5);
      head.position.set(x,y,thickness-12);
      b.add(pad,head);
    }
    if(mode!=='whole')return;
    const colours=[0xe55430,0x2858aa,0xffcf35,0x2858aa,0xe55430];
    d.balls.forEach(([rest,y,centre],i)=>{
      const mesh=new T.Mesh(ball,paint(colours[i]));
      mesh.name='ball';b.add(mesh);
      animations.push(t=>{
        const f=ease(Math.max(0,t-i*360),1870);
        const x=Math.sign(rest)*data.track.travel[Math.round(f*(data.track.travel.length-1))][0];
        const {start,rise,rollingRadius,radians}=item.smooth?d.roll:d.squareRoll;
        const u=Math.max(0,Math.abs(x)-start)*(rise.length-1)/(400-start);
        const sample=values=>T.MathUtils.lerp(values[Math.floor(u)],values[Math.ceil(u)],u%1);
        mesh.position.set(x,y,centre+sample(rise));
        mesh.rotation.y=Math.sign(x)*(Math.min(Math.abs(x),start)/rollingRadius+sample(radians));
      });
    });
  }
  function lane({item:o,y}){
    const b=new T.Group();
    root.add(b);b.position.y=y;
    if(isBoard(o))return board(b,o);
    const {kind:k,smooth,magnet}=o,d=data[k],finish=coating(o);
    function add(parent,shape,material,name){
      const mesh=new T.Mesh(shape,material);
      mesh.name=name;parent.add(mesh);return mesh;
    }
    function addPart(parent,row){
      const [,key,col,m]=row;
      return position(add(parent,geo(k,key),hardware[col]||finish,key),m);
    }
    for(const [name,key,col,m] of d.base){
      if(mode==='inside'&&!['Bottom','Middle','Tube','Foot'].includes(key))continue;
      const shape=key==='Middle'&&magnet?'optmagnetic':
        !smooth&&key==='Top'?'optsquare':
        !smooth&&['Block','Rail','Stop'].includes(key)?'opt'+(key==='Block'?'squareBlock':key):key;
      const logo=k==='domino'?key==='Block'&&m[0][3]===0:key==='Top';
      const mesh=add(b,geo(k,logo?markedShape(o,shape):shape),hardware[col]||finish,key);
      position(mesh,m);
      if(k!=='track')mesh.position.x-=480;
      if(logo)applyMark(mesh,o);
    }
    if(magnet){
      for(const [key,dims,x,y,angle] of d.variants.hardware){
        const piece=add(b,box,key==='Magnet'?metal:dark,key);
        piece.scale.fromArray(dims);piece.position.set(x,y,18);
        piece.rotation.z=angle*Math.PI/180;
      }
    }
    if(mode==='inside')return;
    if(k==='pendulum'){
      const arm=new T.Group();
      arm.position.z=d.pivot;b.add(arm);
      for(const row of d.moving){
        const mesh=addPart(arm,row);
        mesh.position.x-=480;mesh.position.z-=d.pivot;
      }
      let a=d.angle*Math.PI/180,v=0;
      const arc=[];
      while(a>0){
        arc.push(a);
        v-=.0005*9810/d.length*Math.sin(a);
        a+=v*.001;
        v-=.0005*9810/d.length*Math.sin(a);
      }
      const half=2*arc.length;
      arc.push(0);
      animations.push(t=>{
        const f=ease(t,half);
        arm.rotation.y=(f<=.5?1:-1)*arc[Math.round(Math.min(f,1-f)*half)];
      });
    }else if(k==='domino'){
      const cards=d.xs.map((x,j)=>{
        const card=new T.Group();b.add(card);
        card.position.set(x-480,0,d.pivot);
        for(const row of d.unit)addPart(card,row);
        card.rotation.order='YZX';
        if(d.reverse[j])card.rotation.z=Math.PI;
        return card;
      });
      animations.push(t=>{
        const row=d.angles[Math.round(ease(t+1700,3750)*(d.angles.length-1))];
        cards.forEach((card,j)=>card.rotation.y=row[j]);
      });
    }else{
      const straight=k==='track';
      const ballMesh=add(b,ball,paint(straight?0xe55430:0x2858aa),'ball');
      const run=smooth?d.motion:d.variants.motion;
      const samples=straight?d.travel:run.travel;
      animations.push(t=>{
        const f=straight?ease(t+(layout.length>1?520:0),1870):(t%run.duration)/run.duration;
        let [x,z,r]=samples[Math.round(f*(samples.length-1))];
        if(straight&&!smooth){
          const u=Math.max(0,Math.abs(x)-240)*4;
          const rise=d.variants.rise;
          z=T.MathUtils.lerp(rise[Math.floor(u)],rise[Math.ceil(u)],u%1);
        }
        ballMesh.position.set(straight?-x:x,0,(straight?d.centre:smooth?40+d.low:d.variants.centre)+z);
        ballMesh.rotation.y=straight?-r:r;
      });
    }
  }
  const floor=new T.Mesh(new T.PlaneGeometry(4800,4800),new T.ShadowMaterial({opacity:.16}));
  floor.position.z=-2.76;
  floor.customDepthMaterial=new T.MeshDepthMaterial({visible:false});
  floor.material.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec2 world;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nworld=position.xy;');
    shader.fragmentShader='varying vec2 world;\n'+shader.fragmentShader.replace('#include <tonemapping_fragment>',
      'gl_FragColor.a *= 1.-smoothstep(475.,655.,abs(world.x));\n#include <tonemapping_fragment>');
  };
  scene.add(floor);
  const target=new T.Vector3();
  function draw(){
    if(!layout.length)return;
    if(mode==='wrap'){
      target.set(data.stations[0]+1,layout[0].y-69,data.cordHeight-3);
      return display.frame(target,[72,50],96);
    }
    const close=mode==='mark',inside=mode==='inside';
    if(close){
      if(layout.length===1&&isBoard(layout[0].item)){
        target.set(-447,0,35);
        return display.frame(target,[240,140],420);
      }
      target.set(-440,0,40);
      return display.frame(target,[160,144],300);
    }
    // Fit the projected motion envelope, including the legs and raised ball.
    // The full height only occurs around the central pivot.
    const last=layout.at(-1);
    const ref=Math.max(1110,last.y*2+(isBoard(last.item)?data.board.width:120)+250),distance=ref*1.52;
    const direction=display.direction();
    camera.position.copy(direction);
    camera.lookAt(0,0,0);
    const inverse=camera.quaternion.clone().invert();
    const points=[];
    function limits(x,y,z,half=60){
      for(const a of [-x,x])for(const b of [y-half,y+half]){
        points.push(new T.Vector3(a,b,z).applyQuaternion(inverse));
      }
    }
    layout.forEach(({item:lane,y})=>{
      if(isBoard(lane)){
        const half=data.board.width/2;
        limits(480,y,-3,half);limits(480,y,37,half);
        if(mode==='whole')limits(440,y,92,half-20);
        return;
      }
      limits(480,y,-3);limits(480,y,inside?24:36);
      if(inside)return;
      if(lane.kind==='pendulum'){
        limits(26,y,490);limits(359,y,300,36);
      }else if(lane.kind==='curve')limits(426,y,data.curve.deck+151,44);
      else if(lane.kind==='domino')limits(435,y,175,35);
      else limits(423,y,90,35);
    });
    let x=0,y=0,w,h;
    for(let i=0;i<3;i++){
      const box=new T.Box2();
      for(const p of points){
        const scale=distance/(distance-p.z);
        box.expandByPoint(new T.Vector2((p.x-x)*scale,(p.y-y)*scale));
      }
      x+=(box.min.x+box.max.x)/2;y+=(box.min.y+box.max.y)/2;
      w=box.max.x-box.min.x;h=box.max.y-box.min.y;
    }
    // Compensate for the shared stage's tilt bias, retaining the mobile controls inset.
    const aspect=canvas.clientWidth/canvas.clientHeight;
    const span=Math.max(w,h*aspect)*1.02;
    const tilt=direction.z;
    y+=.11*tilt*Math.sqrt(Math.max(0,1-tilt*tilt))*Math.min(1,span/ref,ref*aspect/span)*1.10*span/aspect;
    target.set(x,y,0).applyQuaternion(camera.quaternion);
    display.frame(target,[w*1.02,h*1.02],ref);
  }
  function play(on){
    playing=on;
    cancelAnimationFrame(raf);
    $('play').setAttribute('aria-pressed',String(on));
    $('play').setAttribute('aria-label',on?'Pause motion':'Play motion');
    if(on){stamp=performance.now();raf=requestAnimationFrame(tick)}
  }
  function tick(now){
    // A queued frame can carry a timestamp just before the click.
    clock+=T.MathUtils.clamp(now-stamp,0,120);stamp=now;
    animations.forEach(fn=>fn(clock));renderer.render(scene,camera);
    if(playing)raf=requestAnimationFrame(tick);
  }
  function reset(){
    display.resetPan();
    orbit.yaw=mode==='wrap'?-.47:mode==='mark'?(isBoard(layout[0].item)?-Math.PI/2:-1.27):home()?-.71:-.67;
    orbit.pitch=mode==='wrap'?.34:mode==='feet'?-.64:mode==='mark'?1.04:mode==='inside'?1.16:layout.length>1?.47:layout[0]?.item.kind==='pendulum'?.34:.53;
    orbit.zoom=1;
    draw();
  }
  function show(items,view='whole',fresh=true){
    if(fresh||mode!==view){play(false);clock=0}
    const changed=mode!==view;
    mode=view;
    const boards=items.filter(isBoard),lanes=items.filter(o=>!isBoard(o));
    const row=lanes.length*120,gap=65;
    const boardWidth=data.board.width;
    const width=row+boards.length*boardWidth+Math.max(0,boards.length-(row?0:1))*gap;
    const centre=(row-width)/2;
    layout=lanes.map((item,i)=>({item,y:120*i+60-width/2}))
      .concat(boards.map((item,i)=>({item,y:row+(row?gap:0)+boardWidth/2+i*(boardWidth+gap)-width/2})));
    root.clear();animations=[];
    layout.forEach(lane);
    join(row,centre);
    animations.forEach(fn=>fn(clock));
    $('play').hidden=mode!=='whole';
    if(fresh||changed)reset();else draw();
  }
  $('play').onclick=()=>play(!playing);
  return {draw,reset,show,start(){},actions:{tap:()=>{if(mode==='whole')play(!playing)}}};
}
