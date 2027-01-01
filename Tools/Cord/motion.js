function createProject({T,$,data,scene,display,orbit,camera,canvas,renderer}) {
  const scheme = [
    ['Blue · Yellow · Blue','#1c68ba','#f2d422','#1c68ba'],
    ['Red · White · Red','#c32929','#eeeeec','#c32929'],
    ['Teal · Orange · Teal','#019b83','#f27327','#019b83'],
    ['Pink · Blue · Green','#f44a66','#1c68ba','#01b949']
  ];
  const controls=createPlayback($,update,toggle,'pattern');
  const coat=createPaint($('coat'),update), tint=createPaint($('cards'),update,'green');
  scheme.forEach(([label],i)=>$('palette').add(new Option(label,i)));
  $('palette').onchange=update;
  const wood=createPlywood(T,data,draw), board=wood.material(), cards=wood.material();
  const finish=createFinish(T,data,draw);
  const surface=(color,metalness=0,roughness=.7)=>new T.MeshStandardMaterial({
    color,metalness,roughness,side:T.DoubleSide,shadowSide:T.BackSide
  });
  const mats={Birch:surface(0xe4b67c),Teal:surface(0x298889),Steel:surface(0xb7c5cf,.32,.38),
    Bar:surface(0x495668,.4,.32),Rubber:surface(0x303337),Walnut:surface(0x966446),Honey:surface(0xc18951),
    Maple:surface(0xecc28e),Stem:surface(0x374555),Amber:surface(0xf47818,0,.62)};
  const Layer={Block:'blocks',Card:'cards',Shaft:'pins',Holder:'pins',Rivet:'rivets',Top:'deck',Middle:'middle',
    Frame:'frames',Bush:'pivot',Spindle:'pivot',Spacer:'pivot',Collar:'pivot',Cap:'pivot',Bob:'bob',Stem:'arms',Pin:'arms',Strip:'arms',
    Bottom:'base',Foot:'base',Tube:'tubes',Rail:'rails',Stop:'stops'};
  const shapes={},parts=[],solids=[],balls=[],hinges=[],swingParts=[],shadows=[];
  const transform=m=>new T.Matrix4().set(...m.flat());
  function decode(str,Type){
    return new Type(Uint8Array.from(atob(str),ch=>ch.charCodeAt(0)).buffer);
  }
  for(const [key,[v,f]] of Object.entries(data.meshes)){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(decode(v,Float32Array),3));
    g.setIndex(new T.BufferAttribute(decode(f,Uint16Array),1));
    const geometry=key.startsWith('T_')||key==='P_Bob'?g:g.toNonIndexed();
    geometry.computeVertexNormals();geometry.computeBoundingBox();
    shapes[key]=geometry;
  }
  const clock=data.timing;
  const query=new URLSearchParams(location.search);
  const look=$('look');
  const inspection=()=>['seats','rivet','slices','cord','rest'].includes(look.value);
  look.value=Array.from(look.options).some(o=>o.value===query.get('view'))?query.get('view'):data.defaultView;
  const threadCurve=data.defaultView==='curve';
  const curved=()=>['curve','mixed','low','rest'].includes(look.value)||(threadCurve&&look.value==='cord');
  const hanging=()=>['pendulum','pendulumSet'].includes(look.value)||(data.defaultView==='pendulum'&&look.value==='cord');
  const group=()=>({pendulum:[2],pendulumSet:[1,2,3],curve:[2],rest:[2],mixed:[0,1,2],low:[1,2],single:[2],three:[1,2,3],wrap:[1,2,3],domino:[0],cord:threadCurve||hanging()?[1,2]:[0,1],seats:[0],rivet:[0],support:[0],slices:[0],front:[0,1],pocket:[0,1]})[look.value]||[0,1,2,3,4];
  const descriptions={
    pendulum:'Tap the ball to let go. It swings through the frame and waits for you at the other end.',
    pendulumSet:'Tap each ball in turn or press Play to see all three move together.',
    curve:'Lift the ball out of its seat. Move it 30 mm towards the middle and let go. Tap the ball to try a return.',
    rest:'The end wall and both rails finish at the same height. A single circular cut takes 3 mm from each inside face.',
    mixed:'One pair of cords joins the cards, the straight lane and the curve.',
    low:'At the centre of the curve the ball sits 24 mm higher than it does in the straight pocket. Tap either ball to move it.',
    single:'Roll the ball from pocket to pocket. The two tubes stay in the lane when you remove the cords.',
    wrap:'I take the braid under the stick, back over it and down behind it. Then I make one clockwise turn around the cord coming out of the tube.',
    three:'Line up the ends and pass a cord through each row of tubes. Fit the tabs into the next lane.',
    domino:'The cards pivot between the top two sheets. A low block catches the last card.',
    cord:'The top sheets are hidden. Separate the lanes to follow one cord through both tubes. The sticks sit outside the row.',
    all:'Two cords pass through all five lanes. Tap any ball or card to send it across.',
    front:'The 48 mm block sits in the middle. Both corners stay level with the Track.',
    support:'The square edge catches the card. The three edges facing your hand have a 6 mm roundover.',
    slices:'The block is lifted 20 mm to show the flat surface underneath.',
    pocket:'The pin sits between two sheets. The long edge stays level with the neighbouring track.',
    seats:'Top sheets and cards hidden. The pins drop into the middle sheet before the top goes on.',
    rivet:'Centre card on its own. Two recessed rivets pass through the thicker part of the aluminium and the plywood.'
  };
  const lanes=clock.delay.map((delay,i)=>({delay,time:-delay,one:false,duration:i===0||i===4?clock.wave:clock.ball}));
  let running=false,last=0,raf=0,render=false,spread=0,started=false;
  const loss=$('loss');
  data.curve.motions.forEach(({loss:q},i)=>loss.add(new Option((q*100)+'% of ball weight',i)));
  loss.value='1';
  const trial=()=>data.curve.motions[+loss.value];
  const period=i=>i===2&&hanging()?lanes[i].duration:i===2&&curved()?trial().duration+650:clock.half;
  const angle=$('angle'),arc=[],offset=new T.Matrix4().makeTranslation(0,0,-data.pendulum.pivot);
  angle.max=data.pendulum.limit;
  // Ideal pendulum. Integrate angular acceleration in 1 ms steps until
  // vertical, then mirror the quarter cycle so the opposite catch is exact.
  function release(){
    const a=T.MathUtils.degToRad(+angle.value),g=9810/data.pendulum.length;
    let theta=a,v=0;
    arc.length=0;
    while(theta>0){
      arc.push(theta);
      v-=.0005*g*Math.sin(theta);
      theta+=.001*v;
      v-=.0005*g*Math.sin(theta);
    }
    const half=2*arc.length;
    arc.push(0);
    lanes[2].duration=half;
    lanes[2].time=0;
    $('deg').textContent=angle.value+'°';
    const reach=2*data.pendulum.length*Math.sin(a);
    $('swingEstimate').textContent=Math.round(reach)+' mm between catches. About '+(half/1000).toFixed(2)+' s each way in an ideal swing.';
  }
  angle.oninput=()=>{stop();release();update()};
  const pick=createPartPicker(T,canvas,camera,()=>solids);
  function add(key,colour,m,role,lane){
    const isTrack=key.startsWith('T_');
    const layer=role==='curve'||key.startsWith('P_')?Layer[key.slice(2)]:isTrack?(Layer[key.slice(2)]||({ball:'balls',dowel:'dowels'})[role]):Layer[key];
    const bare=role==='ball'?surface([0x1c68ba,0xf2d422,0x1c68ba][lane-1],0,.32):key==='P_Stem'?mats.Stem:mats[colour];
    if(role==='wood')bare.flatShading=true;
    if(!bare||!layer)throw Error(key+' has no material or layer');
    const mesh=new T.Mesh(shapes[key],bare);
    mesh.name=key;
    mesh.userData.role=role;
    mesh.userData.lane=layer==='cards'||key==='Holder'||role==='ball'||layer==='arms'||layer==='bob'?lane:null;
    mesh.matrixAutoUpdate=false;
    const painted=colour==='Birch'?(board):key==='Card'?cards:bare;
    if(role==='wood'||colour==='Birch'||key==='Card')display.outline(mesh);
    const lines=mesh.children.slice();
    const fit=isTrack?finish.prepare(mesh,key.slice(2)):null;
    const item={mesh,base:transform(m),lane,bare,painted,layer,lines,fit};
    if(role==='ball'){
      mesh.matrixAutoUpdate=true;
      item.sign=Math.sign(m[0][3]); balls.push(item);
    }
    if(role==='swing')swingParts.push(item);
    if(key==='Bottom'||key==='C_Bottom'||key==='P_Bottom'){
      const shadow=tableShadow(T,mesh.geometry);
      shadows.push(shadow); mesh.add(shadow);
    }
    scene.add(mesh); parts.push(item); solids.push(mesh);
    return item;
  }
  for(const [key,colour,m,role] of data.rows){
    const lane=role==='curve'||key.startsWith('P_')?2:role==='domino'?(m[1][3]<0?0:4):Math.round(m[1][3]/120)+2;
    add(key,colour,m,role,lane);
  }
  for(const lane of [0,4]) data.axes.forEach((x,i)=>{
    const unit=data.unit.map(([,key,c,m])=>add(key,c,m,'domino',lane));
    for(const item of unit)item.centre=lane===0&&i===5;
    hinges.push({x,i,lane,unit});
  });
  const pivot=new T.Matrix4(),rotation=new T.Matrix4(),flip=new T.Matrix4().makeRotationZ(Math.PI);
  const clamp=T.MathUtils.clamp;
  function across(lane,index){
    // The curve has its own outbound and return legs. Reversing the
    // outbound samples would give the ball back the energy it lost.
    if(index===2&&curved())return Math.min(1,(Math.max(0,lane.time)%period(index))/lane.duration);
    const half=period(index),t=Math.max(0,lane.time)%(2*half);
    return t<half?Math.min(1,t/lane.duration):Math.max(0,1-(t-half)/lane.duration);
  }
  const y=lane=>(lane-(group()[0]+group().at(-1))/2)*(120+spread);
  const cords=createCordPair(T,data,draw);
  scene.add(cords.root);
  function thread(){
    const n=group().length;
    cords.root.visible=active('cord')&&n>1&&['all','cord','three','mixed','low','pendulumSet','wrap'].includes(look.value);
    cords.place(120*n+(n-1)*spread);
  }
  function pose(){
    const progress=lanes.map(across),angles=data.angles;
    for(const {x,i,lane,unit} of hinges){
      const theta=angles[Math.round(progress[lane]*(angles.length-1))][i];
      pivot.makeTranslation(x,y(lane),data.pivot);
      for(const {mesh,base} of unit){
        const m=mesh.matrix.copy(pivot);
        if(mesh.name!=='Shaft'){
          m.multiply(rotation.makeRotationY(theta));
          if(data.reverse[i])m.multiply(flip);
        }
        m.multiply(base);mesh.matrixWorldNeedsUpdate=true;
      }
    }
    if(hanging()){
      const p=progress[2],i=Math.round(Math.min(p,1-p)*lanes[2].duration);
      const theta=p<=.5?arc[i]:-arc[i];
      pivot.makeTranslation(0,y(2),data.pendulum.pivot).multiply(rotation.makeRotationY(theta)).multiply(offset);
      for(const {mesh,base} of swingParts){
        mesh.matrix.copy(pivot).multiply(base);
        mesh.matrixWorldNeedsUpdate=true;
      }
    }
    for(const {mesh,lane,sign,base} of balls){
      const onCurve=lane===2&&curved();
      const travel=onCurve?trial().travel:data.travel;
      const f=progress[lane]*(travel.length-1),k=Math.floor(f);
      const left=travel[k],right=travel[Math.ceil(f)];
      const sample=j=>T.MathUtils.lerp(left[j],right[j],f-k);
      if(onCurve){
        const {release,turn,catch:arrival,reset,duration,middle}=trial();
        const t=progress[lane]*duration;
        const low=look.value==='low'&&lanes[2].time===middle;
        const label=low?'At the low point':t<=0||t>=duration?'Resting in the seat':
          t<200?'Lift by hand':t<release?'Place by hand':t<turn?'Rolling away':t<arrival?'Rolling back':
          t<reset?'Catch':'Replace by hand';
        if($('phase').textContent!==label)$('phase').textContent=label;
        mesh.position.set(low?0:sample(0),y(lane),40+data.curve.low+(low?0:sample(1)));
        mesh.rotation.y=low?0:sample(2);
        continue;
      }
      mesh.position.set(sign*sample(0),y(lane),base.elements[14]+sample(1));
      mesh.rotation.y=sign*sample(2);
    }
  }
  const bounds=new T.Box3(),centre=new T.Vector3(0,0,85);
  function draw(){
    const show=render&&renderer.shadowMap.enabled;
    for(const s of shadows)s.visible=show;
    finish.setShadows(show);
    if(look.value==='wrap'){
      return display.frame(new T.Vector3(data.stations[0]+1,y(1)-69,data.cordHeight-3),[72,50],96);
    }
    if(look.value==='cord'){
      bounds.min.set(-487,-155-spread/2,-3);
      bounds.max.set(-383,155+spread/2,43);
      return display.renderBounds(bounds,new T.Vector3(-441,0,data.cordHeight),345+spread);
    }
    if(look.value==='rest'){
      bounds.min.set(-480,-64,data.curve.deck);bounds.max.set(-266,64,data.curve.deck+151);
      return display.renderBounds(bounds,new T.Vector3(-382,0,data.curve.deck+76),180);
    }
    if(look.value==='pocket'){
      const cy=16;
      bounds.min.set(-481,cy-99-spread/2,-3);
      bounds.max.set(-236,cy+99+spread/2,115);
      return display.renderBounds(bounds,new T.Vector3(-358,cy,55),450);
    }
    if(look.value==='front'){
      const cy=y(0)+46+spread/2;
      bounds.min.set(-480,cy-96-spread/2,2);
      bounds.max.set(-331,cy+96+spread/2,126);
      return display.renderBounds(bounds,new T.Vector3(-419,cy,64),350);
    }
    if(['support','slices'].includes(look.value)){
      const cy=y(0),z=look.value==='support'?46:65;
      bounds.min.set(-480,cy-50,10);
      bounds.max.set(-374,cy+50,2*z-10);
      return display.renderBounds(bounds,new T.Vector3(-435,cy,z),213);
    }
    if(look.value==='seats'){
      const cy=y(0);
      bounds.min.set(-475,cy-65,0);bounds.max.set(-275,cy+65,48);
      return display.renderBounds(bounds,new T.Vector3(-375,cy,24),335);
    }
    if(look.value==='rivet'){
      const cy=y(0);
      bounds.min.set(-18,cy-44,10);bounds.max.set(18,cy+44,73);
      return display.renderBounds(bounds,new T.Vector3(0,cy,40),175);
    }
    const half=group().length*60+27+(group().length-1)*spread/2;
    bounds.min.set(-480,-half,-3);bounds.max.set(480,half,hanging()?data.pendulum.pivot+26:curved()?data.curve.deck+151:group().includes(0)?175:85);
    centre.z=hanging()?data.pendulum.pivot/2:look.value==='low'?40+data.curve.low:curved()?bounds.max.z/2:group().includes(0)?70:36;
    display.renderBounds(bounds,centre,group().length===5?1250:1060);
  }
  const active=item=>render||controls.visible(item);
  function update(){
    const slices=look.value==='slices';
    $('contact').textContent=data.contact+' mm';
    $('lean').textContent=data.lean.toFixed(1)+'°';
    $('width').textContent=data.width+' mm';
    $('low').textContent=data.curve.low.toFixed(2)+' mm';
    $('drop').textContent=data.curve.drop.toFixed(1)+' mm';
    for(const el of document.querySelectorAll('.curve-info'))el.hidden=!curved();
    $('trial').hidden=!curved()||inspection();
    if(curved()){
      const {release,catch:arrival,short}=trial();
      $('estimate').textContent='Modelled return in '+((arrival-release)/1000).toFixed(1)+' s, '+short+' mm short of release.';
    }
    const selected=group(),hasCards=selected.includes(0),hasSwing=hanging();
    const hasBalls=selected.some(i=>i>0&&i<4&&!(i===2&&hasSwing));
    $('swingControls').hidden=!hasSwing||inspection();
    for(const el of document.querySelectorAll('.card-info'))el.hidden=!hasCards;
    for(const key of ['cards','palette']){
      const hide=key==='cards'?!hasCards:!hasBalls;
      $(key).hidden=hide;document.querySelector('label[for="'+key+'"]').hidden=hide;
    }
    $('strip').hidden=!hasBalls;
    $('station').textContent=(480+data.stations[0])+' mm';
    $('tubeHeight').textContent=data.cordHeight+' mm';
    $('gap').parentElement.hidden=render||selected.length===1;
    spread=render||selected.length===1?0:+$('gap').value;
    thread();
    const hasStraight=selected.some(i=>i===1||i===3||(i===2&&!curved()&&!hasSwing));
    const available={frames:hasSwing,pivot:hasSwing,arms:hasSwing,bob:hasSwing,
      rails:curved(),stops:curved(),dowels:hasStraight,balls:hasBalls,
      cards:hasCards,rivets:hasCards,blocks:hasCards,pins:hasCards,cord:selected.length>1};
    for(const el of document.querySelectorAll('[data-part]')){
      el.parentElement.hidden=available[el.dataset.part]===false;
    }
    $('mm').textContent=spread+' mm';
    board.color.set(coat());cards.color.set(tint());
    const colours=scheme[+$('palette').value].slice(1);
    for(const {mesh,base,lane,bare,painted,layer,lines,fit,centre} of parts){
      const matches=lane!==2||layer==='tubes'||(hasSwing?mesh.name.startsWith('P_'):
        !mesh.name.startsWith('P_')&&(layer==='balls'||curved()===(mesh.userData.role==='curve')));
      mesh.visible=matches&&selected.includes(lane)&&active(layer)&&(look.value!=='rivet'||!!centre);
      if(fit) fit(render);
      else {
        mesh.material=render?painted:bare;
        for(const line of lines)line.visible=!render;
      }
      if(mesh.matrixAutoUpdate)continue;
      mesh.matrix.copy(base);
      if(slices&&layer==='blocks')mesh.matrix.elements[14]+=20;
      mesh.matrix.elements[13]+=y(lane)-(lane-2)*120;
      mesh.matrixWorldNeedsUpdate=true;
    }
    pose();
    if(render){
      const visibleBalls=balls.filter(item=>item.mesh.visible);
      finish.configure(visibleBalls,{ground:coat(),colours:visibleBalls.map(item=>colours[item.lane-1])});
      $('strip').style.backgroundColor=coat();
      $('strip').replaceChildren(...colours.map(c=>{
        const dot=document.createElement('span');dot.style.backgroundColor=c;return dot;
      }));
    }
    const play=!slices&&!['cord','rest','wrap'].includes(look.value)&&((hasSwing&&active('bob'))||(hasBalls&&active('balls'))||(hasCards&&active('cards')));
    if(!play)stop();
    controls.enable(play);
    draw();
  }
  function status(){
    const moving=running||lanes.some(l=>l.one);
    controls.playing(moving);
    $('hint').textContent=look.value==='rest'?'Turn on Balls in Layers to see how the ball sits in the three cuts.':look.value==='cord'?'The wooden sticks and cord wraps still need a pull test.':look.value==='slices'?'Choose End block to see the assembled support.':look.value==='rivet'?'Rotate to see both heads. Hide the cards to see the aluminium leaf.':hanging()?(moving?'Tap the hanging ball to catch it.':'Play repeats the swing. The model leaves out friction.') :running?'Stop to try one pass at a time.':
      look.value==='wrap'?'I’d thread the slim end through the tube before adding its tassel. Holding force is unmeasured.':moving?'Tap another ball or card to send it across.':'Tap a ball or card for one pass. Play repeats the pattern.';
  }
  function stop(){
    running=false; lanes.forEach(l=>l.one=false);cancelAnimationFrame(raf);raf=0;status();
  }
  function queue(){
    if(!raf){last=performance.now();raf=requestAnimationFrame(tick)}
    status();
  }
  function tick(now){
    const dt=clamp(now-last,0,110)*$('speed').valueAsNumber/100;
    last=now; raf=0;
    for(const l of lanes){
      if(running) l.time+=dt;
      else if(l.one){
        l.time=Math.min(l.end,l.time+dt);
        if(l.time>=l.end)l.one=false;
      }
    }
    pose();
    renderer.render(scene,camera);
    if(running||lanes.some(l=>l.one))raf=requestAnimationFrame(tick);
    else status();
  }
  function toggle(){
    if(['slices','cord','rest'].includes(look.value)||$('play').hidden)return;
    if(running||lanes.some(l=>l.one))return stop();
    running=true;queue();
  }
  function send(index){
    if(['slices','cord','rest'].includes(look.value)||$('play').hidden)return;
    if(running)return stop();
    const l=lanes[index];
    if(l.one){
      if(index===2&&hanging()){
        l.one=false;
        status();
      }
      return;
    }
    l.time=Math.max(l.time,0);
    const cycle=period(index);
    if(l.time%cycle>=l.duration)l.time=(Math.floor(l.time/cycle)+1)*cycle;
    l.end=l.time-l.time%cycle+l.duration;
    l.one=true;queue();
  }
  const hit=e=>pick(e)?.userData.lane;
  const actions={hover:e=>hit(e)!=null,begin(e){
    const lane=hit(e);if(lane!=null)return {tap:()=>send(lane)};
  }};
  canvas.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return;
    if(e.code==='Space'){e.preventDefault();toggle()}
    const index=group()[+e.key-1];
    if(index!=null&&active(index===0||index===4?'cards':index===2&&hanging()?'bob':'balls'))send(index);
  });
  function reset(){
    stop();controls.reset();display.resetPan();
    const view=look.value;
    $('detail').textContent=descriptions[view];
    orbit.yaw=view==='support'?-.75:view==='slices'?-.91:view==='front'?-1.72:view==='seats'?-.48:view==='rivet'?-1.31:view==='pocket'?-2.28:-.48;
    orbit.pitch=view==='support'?.36:view==='slices'?.51:view==='front'?.31:view==='seats'?1.13:view==='rivet'?.2:view==='pocket'?0.61:.85;
    orbit.zoom=1.05;
    lanes[2].duration=curved()?trial().duration:clock.ball;
    lanes[2].delay=view==='curve'||view==='single'?0:clock.delay[2];
    if(curved()){
      orbit.pitch=view==='low'?0:view==='mixed'?.67:.32;
      orbit.yaw=view==='low'?0:view==='mixed'?-.65:-.16;
    }
    if(hanging()){
      orbit.pitch=view==='pendulumSet'?.42:.31;
      orbit.yaw=view==='pendulumSet'?-.62:-.73;
      lanes[2].delay=0;
      angle.value=data.pendulum.angle;
      release();
    }
    if(view==='wrap')orbit.pitch=.34;
    if(view==='rest'){
      orbit.yaw=1.57;orbit.pitch=1.19;
      document.querySelector('[data-part="balls"]').checked=false;
    }
    if(view==='seats')for(const name of ['deck','cards','blocks']){
      document.querySelector('[data-part="'+name+'"]').checked=false;
    }
    if(view==='cord'){
      orbit.yaw=-.48;orbit.pitch=.78;
      for(const name of ['deck','blocks','cards','balls','pins','rivets','rails','stops','frames','pivot','arms','bob','dowels'])
        document.querySelector('[data-part="'+name+'"]').checked=false;
    }
    $('gap').value=view==='cord'?40:0;
    for(const l of lanes)l.time=inspection()?l.duration/2:-l.delay;
    if(view==='rest')lanes[2].time=0;
    if(view==='low')lanes[2].time=trial().middle;
    update();status();
  }
  // Inspection details use a temporary assembled layout in Render.
  let savedDetail=null;
  function setView(view){
    render=view==='render';controls.close();
    if(render&&inspection()){
      savedDetail={
        view:look.value,gap:$('gap').value,orbit:{...orbit},
        layers:Array.from($('visibility').querySelectorAll('[data-part]'),el=>[el,el.checked]),
        times:lanes.map(l=>l.time)
      };
      look.value=look.value==='cord'?(hanging()?'pendulumSet':'mixed'):look.value==='rest'?'curve':'domino';
      reset();link();
    }else if(!render&&savedDetail){
      look.value=savedDetail.view;
      reset();
      $('gap').value=savedDetail.gap;
      Object.assign(orbit,savedDetail.orbit);
      for(const [el,checked] of savedDetail.layers)el.checked=checked;
      lanes.forEach((lane,i)=>lane.time=savedDetail.times[i]);
      savedDetail=null;
      update();link();
    }else update();
    if(!started){
      started=true;
      if(render&&look.value==='all'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)toggle();
    }
  }
  function link(){
    if(!location.protocol.startsWith('http'))return;
    const u=new URL(location.href);
    u.searchParams.set('view',look.value);
    history.replaceState(null,'',u.href);
  }
  look.onchange=()=>{
    savedDetail=null;
    if(inspection()&&render)location.hash='inspect';
    reset();link();
  };
  loss.onchange=()=>{
    const lane=lanes[2];
    lane.duration=trial().duration;
    lane.time=look.value==='low'?trial().middle:0;
    lane.end=lane.duration;
    update();
  };
  $('gap').oninput=update;
  $('speed').oninput=()=>{$('rate').textContent=(+$('speed').value/100).toFixed(2)+'×'};
  $('speed').oninput();
  return {draw,reset,actions,setView,start(){
    if(inspection()&&location.hash!=='#inspect')location.replace('#inspect');

    reset();
  }};
}
