// One reusable pair per viewer. Local +Y enters the tube from the outside.
function createCordPair(T,data,draw){
 const pi=Math.PI, tau=2*pi, V=(...a)=>new T.Vector3(...a);
 function group(parent=single){const g=new T.Group();parent.add(g);return g}
 function material(color,roughness=.76,metalness=0){return new T.MeshStandardMaterial({color,roughness,metalness,side:T.DoubleSide})}
 function mesh(parent,g,m,x=0,y=0,z=0){
  const o=new T.Mesh(g,m);parent.add(o);o.position.set(x,y,z);return o
 }
 const brass=material(0xd79842,.33,.32),navy=material(0x102e43),red=material(0xda4920),linen=material(0xffdfad);
 const single=new T.Group(), ends=group(single), path=group(single), stick=group(single), tassel=group(single);
 const walnut=material(0x85452b,.54);
 const grain=new T.TextureLoader().load(data.grain,()=>draw());
 grain.wrapS=grain.wrapT=T.RepeatWrapping;grain.repeat.set(.21,.32);grain.colorSpace=T.SRGBColorSpace;grain.anisotropy=4;
 walnut.map=grain;walnut.color.setHex(0xe4ab8d);
 function turned(profile,m){
   const o=mesh(stick,new T.LatheGeometry(profile.map(([x,r])=>new T.Vector2(r,x)),64),m,0,-10.65,6.03);
   o.rotation.z=-pi/2;return o
 }
 const half=[[0,4.5],[17.7,4.5],[18,4.38],[19,4.38],[19.3,4.5],[22.75,4.5],[23.36,4.42],[24,4.14],[24.54,3.63],[24.88,2.95],[25,2.25],[25,0]];
 turned([...half.slice(1).reverse().map(([x,r])=>[-x,r]),...half],walnut);
 for(let sign of [-1,1]){
   const band=(l,r,c)=>turned([[sign*l,4.49],[sign*r,4.49]],c);
   band(17.76,18.34,navy);band(18.34,18.65,brass);band(18.65,19.24,navy);
   turned([[sign*20.1,4.505],[sign*20.33,4.505]],brass);
 }
 // Local +Y goes into the tube. +Z is up. Clockwise is viewed from outside.
 const coords=[V(0,6,0),V(0,0,0),V(0,-5,0),V(0,-8,0)];

 for(let i=0;i<=36;i++){
   const a=1.5*pi*i/36;
   coords.push(V(3.21*(.5-.5*Math.cos(pi*i/36)),-10.65-6.03*Math.sin(a),6.03-6.03*Math.cos(a)));

 }
 coords.push(V(3.21,-4.62,3.3));
 for(let i=0;i<=48;i++){
   const a=tau*i/48, smooth=T.MathUtils.smoothstep(i/48,.09,.69);
   coords.push(V(3.21*Math.cos(a),-4.62+3.095*smooth,-3.21*Math.sin(a)))
 }

 coords.push(V(3.95,-1.55,-2.16),V(6.88,-1.96,-4.2),V(9,-3.8,-7.2),V(10.6,-6.8,-10.8),V(12,-10.2,-14.2));
 const line=new T.CatmullRomCurve3(coords);
 line.arcLengthDivisions=2500;
 const total=line.getLength(), steps=Math.ceil(total*8);

 const last=line.getPoint(1),axis=line.getTangent(1);
 const palette=[0xef4e21,0xf67521,0xffdb94,0x12868b,0x12304d,0x133352,0x00707a,0xffcb65].map(c=>material(c,.57));
 function braid(parent,curve,steps,turns){
  const basis=curve.computeFrenetFrames(steps,false),points=curve.getSpacedPoints(steps);
  mesh(parent,new T.TubeGeometry(curve,steps,.86,12,false),navy);
  // Two families of helices alternate over and under. Flatten each bundle across its width.
  for(let j=0;j<8;j++){
    const dir=j<4?1:-1,verts=[],faces=[],sides=8;
    for(let i=0;i<=steps;i++){
      const phase=tau*turns*i/steps,a=j*pi/2+dir*phase;
      const n=basis.normals[i],b=basis.binormals[i];
      const radial=V().addScaledVector(n,Math.cos(a)).addScaledVector(b,Math.sin(a));
      const lateral=V().crossVectors(basis.tangents[i],radial);
      const lift=1.005+dir*.209*Math.cos(4*phase);
      for(let k=0;k<sides;k++){
        const t=k*tau/sides;
        let p=points[i].clone().addScaledVector(radial,lift+.28*Math.cos(t)).addScaledVector(lateral,.55*Math.sin(t));
        verts.push(p.x,p.y,p.z);
        const u=i*sides+k,v=i*sides+(k+1)%sides;
        if(i)faces.push(u-sides,v-sides,u,u,v-sides,v)
      }
    }
    const geom=new T.BufferGeometry();
    geom.setAttribute('position',new T.Float32BufferAttribute(verts,3));geom.setIndex(faces);geom.computeVertexNormals();
    mesh(parent,geom,palette[j]);
  }
 }
 path.name='Braided wrap';
 braid(path,line,steps,total/9.3);
 function wrap(obj,a,b,r,m,origin=last,t=axis){
  let loc=origin.clone().addScaledVector(t,(a+b)/2);
  const band=mesh(obj,new T.CylinderGeometry(r,r,b-a,36),m,...loc.toArray());
  band.quaternion.setFromUnitVectors(V(0,1,0),t)
 }
 // A slim whipped tip under each tassel. The threading-end tassel is shown fitted last.
 tassel.name='Brush tassel';
 stick.name='Walnut stick';
 wrap(ends,-.4,3.1,1.48,navy);
 for(let i=0;i<13;i++)wrap(ends,-.2+i*.25,i*.25,1.51,i===2||i===10?brass:navy);
 wrap(tassel,.3,3.9,2.09,navy);
 for(let i=0;i<14;i++)wrap(tassel,.5+i*.225,.69+i*.225,2.16,i<2||i===11?brass:i<6?red:navy);
 let seed=341;function random(){seed=(seed*16807)%2147483647;return seed/2147483647}
 const tuft=[red,red,navy,brass,linen,material(0xf37826),material(0x087d82),red];
 const fuzz=group(tassel);
 const merged=tuft.map(()=>({v:[],f:[]}));
 for(let i=0;i<96;i++){
  const a=i*2.39996,r=Math.sqrt((i+.5)/96),len=11.6+random()*3.5;
  const u=Math.cos(a)*r,v=Math.sin(a)*r;
  let p=[];
  for(let k=0;k<=5;k++){
    const t=k/5, spread=1.66+3.35*t**.8;
    const c=last.clone().addScaledVector(axis,3.6+len*t);
    c.x+=spread*u+.18*t*Math.sin(i+k);c.y+=spread*.48*v-2*t*t;
    c.z=Math.max(-23.19+random()*.2,c.z+spread*.55*v+3.3*t*t);
    p.push(c)
  }
  const g=new T.TubeGeometry(new T.CatmullRomCurve3(p),10,.18+.064*random(),5,false);
  const z=merged[i%8],off=z.v.length/3;
  z.v.push(...g.attributes.position.array);for(let n of g.index.array)z.f.push(n+off);
  g.dispose()
 }
 merged.forEach(({v,f},i)=>{
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();mesh(fuzz,g,tuft[i])
 });
 // One continuous braid between the two 6 mm tails inside each tube.
 // Scale only the hidden span when the lanes are separated for inspection.
 const span=new T.Group();
 braid(span,new T.LineCurve3(V(0,-174,0),V(0,174,0)),960,36);
 const root=new T.Group(),runs=[];
 for(const x of data.stations){
   const strand=span.clone();
   strand.name='Cord';
   strand.position.set(x,0,data.cordHeight);
   root.add(strand);
   const tips=[-1,1].map(side=>{
     const end=single.clone();
     end.name='Cord wrap';
     end.rotation.z=side>0?pi:0;
     end.position.set(x,0,data.cordHeight);
     root.add(end);
     return end;
   });
   runs.push({strand,tips});
 }
 return {root,place(length,centre=0){
   root.position.y=centre;
   for(const {strand,tips} of runs){
     strand.scale.y=(length-12)/348;
     tips[0].position.y=-length/2;
     tips[1].position.y=length/2;
   }
 }};
}
