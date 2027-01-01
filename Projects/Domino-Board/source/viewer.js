function createProject({T, $, data, scene, display, orbit, renderer, camera, canvas}) {
  const mats={Maple:0xefce9f,Steel:0x7197b2,Bar:0x394857,Rubber:0x263336,Hub:0xac652b,Birch:0xe6bf8c,Edge:0xb98451,Teal:0x159c98,Amber:0xf7a427,Lake:0x336dac};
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
  let group,mode,wasDocking=false,cut=false,focus,width,items=[],running=false,dir=1,now=0;
  const controls=createPlayback($,update,togglePlay,'wave');
  let finished=false,paint,lifting=false;
  function setupPaint(){
    const wood=createPlywood(T,data.finish,redraw);
    const board=wood.material(), cards=wood.material(data.cardStock);
    const cover=data.dock?wood.material(data.dock.skin):board;
    const boardColour=createPaint($('coat'),repaint);
    const cardColour=createPaint($('cards'),repaint,'blue');
    const shadows=new Map();
    function repaint(){
      board.color.set(boardColour());
      cover.color.copy(board.color);
      cards.color.set(cardColour());
      redraw();
    }
    repaint();
    return {board,cover,cards,shadows};
  }
  function showFinish(){
    if(finished)paint??=setupPaint();
    const baseOnly=$('join').value==='base';
    $('cards').hidden=baseOnly;
    document.querySelector('label[for="cards"]').hidden=baseOnly;
    if(baseOnly)$('alignment').textContent=finished?
      'The 1 mm birch cover stays on the base when you lift off the lane.':
      'Switch off Cover in Layers to see the ten magnets and their steel strips.';
    for(const item of items){
      const {node,layer,inspect,key}=item;
      if(!inspect)continue;
      if(layer===($('join').value==='solo'?'Top':'Bottom') && finished && !item.shadow){
        // The Track uses a centred origin. The Domino base starts at a corner.
        if(!paint.shadows.has(key)){
          node.geometry.computeBoundingBox();
          paint.shadows.set(key,tableShadow(T,node.geometry));
        }
        const shadow=paint.shadows.get(key);
        item.shadow=shadow.clone();
        item.shadow.customDepthMaterial=shadow.customDepthMaterial;
        node.add(item.shadow);
      }
      if(item.shadow)item.shadow.visible=finished;
      if(item.outline)item.outline.visible=!finished;
      // The cover has its own cut profile. Keep the middle sheet bare underneath.
      node.material=finished && !(data.dock && key==='Middle') ? (layer==='Card'?paint.cards:layer==='Cover'?paint.cover:paint.board) : inspect;
    }
  }
  function docking(){
    return mode==='magnetic' && ['dock','hook','catch'].includes($('join').value);
  }
  function assembling(){
    return mode==='caps'||mode==='lock'||mode==='keys';
  }
  function redraw() {
    if(paint)for(const shadow of paint.shadows.values())shadow.material.visible=renderer.shadowMap.enabled;
    const ratio=mode==='magnetic' ? ($('join').value==='five' ? .82 : .61)
      : ({keys:.63,lock:1.04,joint:1.15,detail:1.14,trial:.48,apart:.59}[mode]??.76);
    display.frame(focus,[width,width*ratio],assembling()?530:docking()?width*2.45:width);
  }
  function reset(){
    pause();
    if(mode==='magnetic'||assembling()){
      if(!finished){
        controls.reset();
        if(mode==='keys')for(const input of underside)input.checked=false;
        $('gap').value=lifting?28:0;
      }
      $('pos').value=assembling()||docking()||$('join').value==='stop'?0:500;
      dir=1;
    }
    frameView();
    update();
  }
  function frameView(){
   display.resetPan();
   [orbit.yaw,orbit.pitch,orbit.zoom]=mode==='detail'?[-1,.32,1]:mode==='trial'?[-.38,.37,1]:[-.64,.63,1];
   focus=mode==='detail'?new T.Vector3(14,57,112):new T.Vector3(480,0,84);width=mode==='detail'?262:mode==='trial'?1080:1290;
   if(mode==='magnetic'){
    const [dx,dy]=layouts[$('join').value];
    orbit.yaw=-.48;orbit.pitch=.68;
    focus.set(480+dx/2,dy/2,90);
    width=$('join').value==='five'?1310:1090+dx;
    const layout=$('join').value;
    if(layout==='base'){
      orbit.yaw=-.20;orbit.pitch=1.12;focus.set(480,0,15);
    }
    if(layout==='solo')focus.z-=data.dock.baseHeight;
    if(layout==='hook'||layout==='catch'){
      const hook=layout==='hook';
      orbit.yaw=hook?-.54:-.27;orbit.pitch=hook ? .77 : 1.04;
      focus.set(hook?data.dock.hooks[1]+4:480,0,34);width=hook?113:94;
    }
    if($('join').value==='socket'){
      orbit.yaw=2.63;orbit.pitch=-.97;
      focus.set(data.stations[2],dy/2,14);width=108;
    }
    if($('join').value==='stop'){
      orbit.yaw=-.18;orbit.pitch=.16;
      focus.set(59,0,96);width=265;
    }
   }
   if(mode==='caps'){
    orbit.yaw=-.32;orbit.pitch=-.52;
    focus.set(480,-46,data.pivot+data.frameLift+3);width=155;
   }
   if(mode==='lock'){
    orbit.yaw=-.24;orbit.pitch=.29;
    focus.set(34,-14,78);width=213;
   }
   if(mode==='keys'){
    orbit.yaw=.22;orbit.pitch=-1.24;
    focus.set(140,0,12);width=345;
   }
   if(mode==='joint'){orbit.yaw=-1.05;orbit.pitch=.36;focus=new T.Vector3(45,-275,48);width=142}
   if(mode==='bottom'){orbit.yaw=-.36;orbit.pitch=1.27;focus=new T.Vector3(480,0,-13);width=1200}
   if(mode==='apart'){orbit.yaw=-.35;orbit.pitch=.42;focus=new T.Vector3(480,0,120);width=1260}
  }
  let animation;
  function actionName(){
    return assembling()||docking()?'assembly':mode==='apart'?'disassembly':'wave';
  }
  function pause(){
   cancelAnimationFrame(animation);
   running=false;
   controls.playing(false,actionName());
  }
  const layouts={alone:[0,0],stop:[0,0],five:[0,0],side:[0,120],offset:[480,120],end:[960,0]};
  if(!data.removable){
    Object.assign(layouts,{solo:[0,0],base:[0,0],dock:[0,0],hook:[0,0],catch:[0,0],pair:[0,120],stagger:[data.pitch*2,120],socket:[0,120]});
    // Show the Track tabs entering the sockets on the right of the R06 base.
    layouts.side=[0,-120];layouts.offset=[480,-120];
  }
  function magneticView(){
   const layout=assembling()?'alone':$('join').value;
   const [dx,dy]=layouts[layout];
   const notes={
    alone:'Tap a card or press Play to start the wave. Once it reaches the end, tap again to send it back.',
    solo:'The frame stays glued to a single sheet. Eight rubber feet support the lane on the table.',
    stop:'The card rests on a 12 mm stop at about 19.5° from upright. Inspect hides the near rail to show the contact point. Render shows how the rail ends sit flush with the end panel.',
    five:data.removable?'Five lanes make a 600 mm board. Tap a card in the centre row to start the wave.':
      'Five lanes on 120 mm centres. The tabs project 6 mm beyond the last lane.',
    pair:'Four round tabs fit into the next lane. In Inspect, choose Open socket to see the joint from underneath.',
    stagger:'Move the lanes apart before shifting one by 480 mm. Two tabs and two pairs of magnets meet.',
    socket:'The socket opens through both lower sheets. The lane with the sockets can lift away. The tab side catches under the birch cover.',
    side:data.removable?'Four pairs line up along the shared edge.':'Four tabs on the Track fit into the base. Four pairs of magnets line up.',
    offset:data.removable?'Two pairs of magnets line up at a 480 mm offset.':'Pull the Track away before shifting it by 480 mm. Two tabs and two magnet pairs still line up.',
    end:'The two centre magnets face each other across the short ends.'
   };
   $('alignment').textContent=notes[layout]??'';
   if(lifting!==(layout==='socket')){
     lifting=layout==='socket';
     $('gap').max=lifting?32:120;
     $('gap').value=lifting?28:0;
   }
   if(lifting)$('model-title').textContent='Open socket';
   $('gap-label').textContent=lifting?'Lift socket side':'Separate layers';
   function add(rows,x,y,casing=false){
    for(const [,key,color,matrix] of rows){
     const layer=key==='MountCard'?'Card':key==='MountDisc'?'Disc':key.startsWith('Trackrod')?'Pin':key.replace(/^Track/,'');
     const part=layer==='Grip'?'Foot':['Body','Insert','Ball'].includes(layer)?'Catch':
       layer==='Pin' && data.dock?'Bottom':layer==='Backer'?'Magnet':layer==='Disc'?'Card':layer==='Cheek'?'Cheek':casing && layer!=='Card'?'Casing':layer;
     const hardware=color==='Steel'||color==='Bar'||color==='Rubber';
     const node=new T.Mesh(shapes[key][0], [mats[color],hardware?mats[color]:mats.Edge]);
     if(lifting && !y && layer==='Bottom')node.material=[mats.Teal,mats.Teal];
     node.matrixAutoUpdate=false;
     node.matrix.makeTranslation(x,y,0).multiply(new T.Matrix4().set(...matrix.flat()));
     node.userData.layer=layer;
     node.userData.playable=layer==='Card' && !y && !docking();
     const outline=color!=='Rubber'?new T.LineSegments(shapes[key][1],lineMat):null;
     if(outline)node.add(outline);
     const inspect=hardware?null:node.material;
     group.add(node);
     const move=casing && !y && (layer==='Card'||layer==='Disc') ? pivot(layer,matrix,data.cardStock) : null;
     items.push({node,key,layer,part,casing,move,outline,inspect,receiver:lifting && y>0,base:node.matrix.clone()});
    }
   }
   const parts=data.magnetic.filter(([,key])=>{
    const deck=key==='Top'||key==='Grip';
    return layout==='base'?!deck:layout==='solo'?deck:true;
   });
   for(const y of layout==='five'?[-240,-120,0,120,240]:[0]){
    add(parts,0,y);
    if(!['base','hook','catch'].includes(layout))add(data.mechanism,0,y,true);
   }
   if(layout==='pair'||layout==='stagger'||lifting){
    add(data.magnetic,dx,dy);
    add(data.mechanism,dx,dy,true);
   }else if(dx||dy)add(data.track,dx,dy);
   const visibleParts=new Set(items.map(item=>item.part));
   for(const input of $('visibility').querySelectorAll('[data-part]')){
     input.closest('label').hidden=!visibleParts.has(input.dataset.part);
   }
   frameView();showFinish();update();
  }
  // Use the actual mating parts, with the wave centred to clear both ends.
  function retract(node,fraction){
    const e=node.matrix.elements;
    e[12]+=(e[12]<480?1:-1)*data.keyTravel*fraction;
  }
  function fitFrame(progress){
    const fittingCaps=mode==='caps';
    const u=fittingCaps?0:progress;
    const slide=30*(1-Math.min(1,u/.4));
    const drop=data.drop*(1-T.MathUtils.clamp((u-.4)/.25,0,1));
    const lift=data.frameLift*(1-T.MathUtils.clamp((u-.65)/.35,0,1));
    const enabled=controls.visible('Casing');
    if(!enabled && running)pause();
    controls.enable(enabled);
    $('wave').hidden=!enabled;
    $('read').textContent=Math.round(100*progress)+'%';
    $('alignment').textContent=fittingCaps?
      (progress<1?'Seat the cards in the lower rails. Slide each cap in from the side over all three leaves.':
        'Check that the discs turn freely. Choose “Fitting the end panels” to continue.'):
      u<.4?'Slide both end panels over the rail ends. Keep the end cards leaning inwards.':
      u<.65?'Lower the panels '+data.drop+' mm. The top of each opening slips behind the hook.':
      u<1?'Keep the joints seated and lower all eight tabs into the deck.':
      'Keep the panels seated as you turn the lane over. Choose “Locking the casing” to see the next step.';
    for(const {node,layer,part,base,casing} of items){
      node.visible=controls.visible(part);
      node.matrix.copy(base);
      if(casing)node.matrix.elements[14]+=lift;
      if(fittingCaps && layer==='MountCap'){
        node.matrix.elements[13]+=Math.sign(base.elements[13])*data.capTravel*(1-progress);
      }
      if(layer==='Key')retract(node,1);
      if(layer==='MountStop'){
        node.matrix.elements[12]+=base.elements[12]<480?-slide:slide;
        node.matrix.elements[14]+=drop;
      }
      node.matrixWorldNeedsUpdate=true;
    }
    redraw();
  }
  function fitKeys(u){
    const enabled=controls.visible('Key');
    if(!enabled && running)pause();
    controls.enable(enabled);
    $('wave').hidden=!enabled;
    $('read').textContent=Math.round(100*u)+'%';
    $('alignment').textContent=u<1?
      'Push each slider '+data.keyTravel+' mm towards the nearest end. The wide part catches both rails and the stem goes through the end panel.':
      'Slide back towards the centre to release the casing. Switch on Bottom in Layers to see the finger slots.';
    for(const {node,layer,part,base} of items){
      node.visible=controls.visible(part);
      node.matrix.copy(base);
      if(layer==='Key')retract(node,1-u);
      node.matrixWorldNeedsUpdate=true;
    }
    redraw();
  }
  function fitDeck(t){
    const {travel,r,hole,exposure}=data.dock;
    const lift=Math.max(0,20-40*t)+Math.max(0,1-t/.24)*34;
    const shift=travel*Math.min(1,2*(1-t));
    // The lower edge of the moving bore depresses the sphere until it clears.
    const d=Math.min(r,Math.max(0,hole-shift));
    const height=Math.min(exposure,lift+r-Math.sqrt(r*r-d*d));
    const detail=$('join').value;
    if(detail!=='dock'){
      const section=$(detail+'-section');
      const extra=Math.max(0,lift-20);
      section.setAttribute('viewBox',[-41-extra/2,-60-extra,82+extra,64+extra].join(' '));
      section.querySelector('.moving-deck').setAttribute('transform','translate('+shift+' '+lift+')');
      if(detail==='catch'){
        const z=data.dock.baseHeight+height-r;
        const seat=data.dock.baseHeight-14;
        $('catch-ball').setAttribute('cy',z);
        const points=Array.from({length:9},(_,i)=>(i===0||i===8?0:i%2?3:-3)+' '+(seat+(z-r-seat)*i/8));
        $('spring').setAttribute('d','M'+points.join(' L'));
      }
    }
    const enabled=!finished && controls.visible('Top');
    if(!enabled && running)pause();
    controls.enable(enabled);
    $('wave').hidden=!enabled;
    $('read').textContent=Math.round(100*t)+'%';
    $('alignment').textContent=finished?'The deck sits under all four hooks.':lift>0?'Lower the deck over the four hooks. The eight feet fit into the long recesses.':
      shift>0?'Slide the lane '+travel+' mm under the hooks. The deck presses the ball down.':
      'The ball rises into the centre hole. Play again to slide the lane free and lift it off.';
    for(const {node,layer,part,base,casing} of items){
      node.visible=finished||controls.visible(part);
      node.matrix.copy(base);
      if(casing||layer==='Top'||layer==='Grip'){
        node.matrix.elements[12]+=shift;
        node.matrix.elements[14]+=lift;
      }
      if(layer==='Ball')node.matrix.elements[14]+=height-exposure;
      node.matrixWorldNeedsUpdate=true;
    }
    redraw();
  }
  function updateMagnetic(angles){
   const gap=finished?0:$('gap').valueAsNumber;
   $('distance').textContent=gap+' mm';
   const cardsOn=$('join').value!=='base' && (finished||controls.visible('Card'));
   if(!cardsOn && running)pause();
   controls.enable(cardsOn);
   $('wave').hidden=!cardsOn;
   $('read').textContent=Math.round($('pos').valueAsNumber/10)+'%';
   for(const {node,layer,part,base,casing,move,receiver} of items){
    const cutaway=$('join').value==='stop' && layer==='MountRail' && base.elements[13]<0;
    node.visible=finished||(!cutaway && controls.visible(part));
    const lift=casing?1:({Top:1,Grip:1,Cover:.67,Clip:-1,Insert:-1,Body:-1,Ball:-1,Magnet:data.dock ? .32 : .48,Backer:data.dock ? .32 : .48,Bottom:-1,Foot:-1.35}[layer]??0);
    if(move)rollCard(node,base,move,angles,data.pivot);
    else node.matrix.copy(base);
    // Separate the sheets with the sliders open in their guides.
    if(layer==='Key' && gap>0)retract(node,1);
    const factor=lifting?Number(receiver):lift;
    node.matrix.elements[14]+=factor*gap-($('join').value==='solo'?data.dock.baseHeight:0);
    node.matrixWorldNeedsUpdate=true;
   }
   redraw();
  }
  $('gap').oninput=update;
  $('join').onchange=()=>{
   const selection=$('join').value;
   load(Object.hasOwn(layouts,selection)?'magnetic':selection);
  };
  // All revisions share the same ten pivot positions.
  function pivot(key,matrix,stock=data.stock){
   const card=key==='Card';
   const t=card?Math.atan2(matrix[0][1],matrix[2][1]):Math.atan2(-matrix[2][0],matrix[0][0]);
   const lane=matrix[1][3]-(card?0:stock/2);
   return [Math.round((matrix[0][3]+(card?stock/2*Math.cos(t):0)-66)/92),t,Math.round(lane/114)];
  }
  function rollCard(node,base,[k,t],angles,z){
   const x=66+k*92;
   node.matrix.makeTranslation(x,0,z).multiply(new T.Matrix4().makeRotationY(angles[k]-t))
     .multiply(new T.Matrix4().makeTranslation(-x,0,-z)).multiply(base);
   node.matrixWorldNeedsUpdate=true;
  }
  // Start the underside detail with the bottom sheet and its feet out of view.
  // Leave both switches usable and restore the previous layout on exit.
  const underside=$('visibility').querySelectorAll('[data-part="Bottom"],[data-part="Foot"]');
  const previous=new Map();
  function load(m){
   if(mode==='keys' && m!=='keys'){
    for(const [input,checked] of previous)input.checked=checked;
    previous.clear();
   }
   if(m==='keys' && mode!=='keys'){
    for(const input of underside){
      previous.set(input,input.checked);
      input.checked=false;
    }
   }
   if(m==='magnetic' && mode!=='magnetic')$('pos').value=500;
   if(m==='magnetic' && $('join').value==='stop')$('pos').value=0;
   mode=m;
   if(wasDocking && !docking() && $('join').value!=='stop')$('pos').value=500;
   wasDocking=docking();
   if(data.dock)for(const key of ['hook','catch'])$(key+'-diagram').hidden=$('join').value!==key;
   pause();
   controls.close();
   cut=false;
   items=[];
   if(group)scene.remove(group);
   group=new T.Group();
   scene.add(group);
   const magnetic=m==='magnetic'||assembling();
   $('model-title').textContent=m==='keys'?'Captive sliders':m==='caps'?'Ginkgo joints':m==='lock'?'End joint':magnetic?($('join').value==='stop'?'End stop':'Magnetic lane'):'Previous frame · R04';
   const title={base:'Magnets Base',solo:'Domino',dock:'Attach the lane',hook:'Z hook',catch:'Spring catch'}[$('join').value];
   if(title)$('model-title').textContent=title;
   $('separation').hidden=assembling()||docking()||$('join').value==='solo';
   if($('hinge'))$('hinge').href=magnetic?'Hinge.html':'Hinge.html?r04';
   $('base-tools').hidden=!magnetic;
   $('frame-tools').hidden=magnetic;
   $('show').hidden=!magnetic;
   $('render').hidden=m!=='magnetic'||docking();
   $('motion').textContent=assembling()||docking()?'Assembly stage':m==='apart'?'Disassembly stage':'Wave position';
   const movable=!['detail','bottom','joint'].includes(m);
   $('wave').hidden=!movable;
   controls.enable(movable);
   if(magnetic){
    if(assembling()||docking())$('pos').value=0;
    if($('join').value==='solo')$('gap').value=0;
    dir=1;
    return magneticView();
   }
   $('cut').textContent=m==='detail'?'Hide cap':'Hide near rail';$('pos').value=m==='board'?500:m==='apart'?0:1000;dir=m==='trial'?-1:1;
   $('cut').textContent=m==='joint'?'Remove ring':m==='bottom'?'Hide border':$('cut').textContent;
   $('cut').hidden=m==='apart';
   $('status').textContent=m==='apart'?'Exploded sequence. Stretch the rings by hand to clear each lip. The model omits elastic deformation.':
   (m==='joint'||m==='bottom')?'The dark loops show seated O-rings. Confirm actual retention on the test piece.':'The slider follows contact geometry. Speed is illustrative. Friction and push force remain untested.';

   for(const [name,key,color,matrix] of data[m==='apart'?'trial':m]){
    let node=new T.Mesh(shapes[key][0],[mats[color],key==='Ring'?mats[color]:mats.Edge]);
    node.matrixAutoUpdate=false;node.matrix.set(...matrix.flat());group.add(node);
    if(key!=='Ring')node.add(new T.LineSegments(shapes[key][1],lineMat));
    const move=m!=='detail'&&(key==='Card'||key==='Disc')?pivot(key,matrix):null;
    const near=m==='joint'?key==='Ring':m==='bottom'?key.includes('Border'):m==='detail'?key==='UpperCut':(key==='Rail'||key==='Cap')&&matrix[1][3]<(m==='board'?-228:0);
    items.push({node,key,move,near,base:node.matrix.clone()})
   }
   $('note').textContent=({joint:'One ring holds both halves of a 60 mm through-tenon. Remove it here to inspect both R2 seats.',bottom:'36 rings underneath. The 18 mm border leaves 6 mm of nominal clearance below the wooden tips.',apart:'Lift the frame as one assembly.',board:'600 × 960   ·   Five independent lanes. The slider drives the blue centre lane.',trial:'144 × 960   ·   Ten cards at 92 mm spacing. Hide the near rail for a side view.',detail:'Exploded pivot   ·   One plain Ø'+data.od+' disc fits each 6 × '+data.ear+' ear and turns in a Ø'+data.bore+' split hole.'})[m];
   frameView();update()
  }
  function update(){
   const u=Number($('pos').value)/1000;
   if(mode==='caps'||mode==='lock')return fitFrame(u);
   if(mode==='keys')return fitKeys(u);
   if(docking())return fitDeck(finished?1:u);
   const half=(mode==='magnetic'?data.cardStock:data.stock)/2;
   const r=Math.hypot(150,half),phi=Math.atan2(half,150),c=Math.asin(46/r)-phi;
   const e=mode==='magnetic'?data.limit:Math.atan2(29,55)-Math.asin(half/Math.hypot(29,55));
   const q=u*9,i=Math.min(9,Math.floor(q+.5)),a=i?i-.5:0,b=i===9?9:i+.5;
   const near=t=>t+Math.asin((92*Math.cos(t)-half)/r)-phi;
   let angles=[(i?-c:-e)*(b-q)/(b-a)+(i===9?e:c)*(q-a)/(b-a)];
   for(let j=0;j<i;j++)angles.unshift(near(angles[0]));
   while(angles.length<10)angles.push(-near(-angles[angles.length-1]));
   if(mode==='magnetic')return updateMagnetic(angles);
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
    rollCard(node,base,move,angles,52);
   }
   $('read').textContent=['detail','bottom','joint'].includes(mode)?'':Math.round(100*u)+'%';redraw()
  }
  $('cut').onclick=()=>{cut=!cut;$('cut').textContent=mode==='joint'?(cut?'Fit ring':'Remove ring'):mode==='bottom'?(cut?'Show border':'Hide border'):(cut?'Show':'Hide')+(mode==='detail'?' cap':' near rail');update()};
  $('pos').oninput=()=>{pause();update()};
  function tick(t){
   if(!running)return;
   // The first browser frame can predate the Play click. Only stop at the
   // destination, never at the endpoint the wave is leaving.
   const elapsed=Math.max(0,t-now);
   now+=elapsed;
   const v=$('pos').valueAsNumber+dir*elapsed/(assembling()||docking()?8:mode==='apart'?10:4);
   $('pos').value=v;
   update();
   if(dir>0?v>=1000:v<=0)pause();
   else animation=requestAnimationFrame(tick);
  }
  function togglePlay(){
   if(running)return pause();
   if($('pos').valueAsNumber===1000)dir=-1;
   if(!$('pos').valueAsNumber)dir=1;
   running=true;
   controls.playing(true,actionName());
   now=performance.now();
   animation=requestAnimationFrame(tick);
  }

  function setView(view){
    finished=view==='render';
    controls.close();
    if(!data.removable && !finished && ['#solo','#base','#dock','#hook','#catch','#stop','#socket','#pair','#stagger'].includes(location.hash)){
      $('join').value=location.hash.slice(1);
      load('magnetic');
    }else if(data.removable && ['#caps','#keys','#lock','#frame'].includes(location.hash)){
      const detail=location.hash==='#frame'?'board':location.hash.slice(1);
      $('join').value=detail;
      load(detail);
    }else if(mode!=='magnetic'){
      $('join').selectedIndex=0;
      load('magnetic');
    }else if(mode==='magnetic'){
      showFinish();
      update();
    }
  }
  const pickPart=createPartPicker(T,canvas,camera,()=>group.children);
  function pickCard(event){
    return mode==='magnetic' && !$('wave').hidden && pickPart(event)?.userData.playable;
  }
  const actions={
    hover:pickCard,
    begin(event){
      if(pickCard(event))return {tap:togglePlay};
    }
  };
  return {draw:redraw,reset,setView,actions,start:()=>load('magnetic')};
}
