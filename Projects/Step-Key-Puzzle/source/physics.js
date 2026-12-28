// Rigid spheres and prescribed moving solids. Millimetres, seconds, Y up.
// Equal solid spheres: divide impulses by mass, I/m = 2 r²/5.
function createPhysics(P){
  const hz=600,dt=1/hz,g=9810,R=10,spinFactor=2.5/R;
  const presets={
    glass:{title:'Glass · wood',mu:.31,bounce:.32,roll:.014,pair:.83,grip:.15},
    varnish:{title:'Glass · varnish',mu:.20,bounce:.44,roll:.007,pair:.83,grip:.15},
    steel:{title:'Steel · varnish',mu:.16,bounce:.36,roll:.005,pair:.88,grip:.12}
  };
  const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x));
  const sq=x=>x*x;
  const cells=Array.from({length:16},(_,i)=>{
    const [x,z]=P.point(i);
    return {i,x,z,lift:P.lift(i),driver:P.lines.findIndex(l=>l.cells.includes(i))};
  });
  const sphere=(x,y,z)=>({x,y,z,vx:0,vy:0,vz:0,wx:0,wy:0,wz:0,q:[0,0,0,1],home:false});
  function create(home,starts,material='glass'){
    const balls=starts.map(i=>{
      const [x,z]=P.point(i);
      return sphere(x,P.level(i,0)+R+.15,z);
    });
    return {home:home.slice(),balls,material:{...presets[material]},h:0,keys:[0,0,0,0],
      held:false,motor:null,count:0,index:0,seconds:0,impacts:0,rimHits:0,peak:0,quiet:0};
  }
  function contact(ctx,a,b,dx,dy,dz,reach,vx=0,vy=0,vz=0,kind='wood'){
    const d2=dx*dx+dy*dy+dz*dz;
    if(d2>reach*reach)return;
    const d=Math.sqrt(d2);
    const x=d?dx/d:0,y=d?dy/d:1,z=d?dz/d:0;
    const speed=x*(a.vx-(b?b.vx:vx))+y*(a.vy-(b?b.vy:vy))+z*(a.vz-(b?b.vz:vz));
    const mat=ctx.w.material;
    const bounce=b?mat.pair:mat.bounce;
    const target=speed < -45 ? -bounce*speed : 0;
    if(speed < -32){
      if(b)ctx.w.impacts++;
      if(kind==='rim')ctx.w.rimHits++;
      ctx.w.peak=Math.max(ctx.w.peak,-speed);
    }
    ctx.cs.push({a,b,x,y,z,vx,vy,vz,target,mu:b?mat.grip:mat.mu,
      overlap:reach-d,jn:0,tx:0,ty:0,tz:0});
  }
  // Alternate normal and tangential impulses. The tangent at a sphere's
  // surface sees linear velocity plus omega cross (-R n). Accumulate and
  // project the friction impulse onto the Coulomb disk for static grip.
  function solve(c){
    const {a,b,x,y,z,vx,vy,vz}=c;
    const dx=a.vx-(b?b.vx:vx),dy=a.vy-(b?b.vy:vy),dz=a.vz-(b?b.vz:vz);
    const vn=x*dx+y*dy+z*dz,inv=b ? .5 : 1;
    const dn=Math.max(-c.jn,(c.target-vn)*inv);
    c.jn+=dn;
    const wx=a.wx+(b?b.wx:0),wy=a.wy+(b?b.wy:0),wz=a.wz+(b?b.wz:0);
    const f=inv/3.5;
    let u=c.tx-f*(dx-vn*x+R*(y*wz-z*wy));
    let v=c.ty-f*(dy-vn*y+R*(z*wx-x*wz));
    let w=c.tz-f*(dz-vn*z+R*(x*wy-y*wx));
    const lim=c.mu*c.jn,mag2=u*u+v*v+w*w;
    if(mag2>lim*lim){
      const k=lim/Math.sqrt(mag2);u*=k;v*=k;w*=k;
    }
    const tx=u-c.tx,ty=v-c.ty,tz=w-c.tz;
    c.tx=u;c.ty=v;c.tz=w;
    const ix=dn*x+tx,iy=dn*y+ty,iz=dn*z+tz;
    const ax=spinFactor*(z*ty-y*tz),ay=spinFactor*(x*tz-z*tx),az=spinFactor*(y*tx-x*ty);
    a.vx+=ix;a.vy+=iy;a.vz+=iz;
    a.wx+=ax;a.wy+=ay;a.wz+=az;
    if(b){
      b.vx-=ix;b.vy-=iy;b.vz-=iz;
      b.wx+=ax;b.wy+=ay;b.wz+=az;
    }
  }
  function correct(c,roll){
    const {a,b,x,y,z}=c;
    // Keep positional recovery separate so compression adds no bounce energy.
    const delta=Math.max(0,c.overlap-.002)*(b ? .36 : .72);
    a.x+=delta*x;a.y+=delta*y;a.z+=delta*z;
    if(b){
      b.x-=delta*x;b.y-=delta*y;b.z-=delta*z;
    }else if(c.jn>0){
      // Contact moment bounded by rolling resistance times normal load and R.
      const k=Math.min(1,spinFactor*roll*c.jn/(Math.hypot(a.wx,a.wy,a.wz)||1));
      a.wx*=1-k;a.wy*=1-k;a.wz*=1-k;
    }
  }
  function integrate(a){
    a.vy-=g*dt;
    a.x+=a.vx*dt;a.y+=a.vy*dt;a.z+=a.vz*dt;
    const [x,y,z,w]=a.q,dx=a.wx*dt/2,dy=a.wy*dt/2,dz=a.wz*dt/2;
    const s=1/Math.sqrt(1+dx*dx+dy*dy+dz*dz);
    a.q[0]=(x+dx*w+dy*z-dz*y)*s;
    a.q[1]=(y+dy*w+dz*x-dx*z)*s;
    a.q[2]=(z+dz*w+dx*y-dy*x)*s;
    a.q[3]=(w-dx*x-dy*y-dz*z)*s;
  }
  // Nearest point on the finite milled cap, including edges and vertical
  // sides. Minimise distance in local x,z by projecting each iterate onto
  // the square or disk. Use exactly the viewer's height function.
  function cap(ctx,a,t){
    const dx=a.x-t.x,dz=a.z-t.z;
    if(Math.abs(dx)>37||Math.abs(dz)>37||a.y>t.top+19||a.y<t.top-27)return;
    const {cos,sin}=t;
    const x=cos*dx-sin*dz,z=sin*dx+cos*dz,y=a.y-t.top;
    let u=x,v=z;
    for(let k=0;k<8;k++){
      const gap=Math.max(0,y-P.surface(u,v));
      let nx=x+gap*9*u/(26*26),nz=z-gap*4/26;
      if(t.lift){
        nx=clamp(nx,-26,26);nz=clamp(nz,-26,26);
      }else if(nx*nx+nz*nz>625){
        const f=25/Math.hypot(nx,nz);nx*=f;nz*=f;
      }
      const close=sq(nx-u)+sq(nz-v)<1e-10;
      u=nx;v=nz;
      if(close)break;
    }
    const top=P.surface(u,v),h=clamp(y,-17,top);
    const rx=cos*u+sin*v,rz=-sin*u+cos*v;
    contact(ctx,a,null,dx-rx,y-h,dz-rz,R,t.omega*rz,t.speed,-t.omega*rx);
  }
  // Axis-aligned boxes, optionally tilted about X for the return channel.
  function box(ctx,a,x,y,z,width,height,depth,tilt=0,kind='wood'){
    const dx=a.x-x,dy=a.y-y,dz=a.z-z;
    if(Math.abs(dx)>width/2+R)return;
    const c=tilt?trackCos:1,s=tilt?trackSin:0;
    const u=c*dy+s*dz,v=c*dz-s*dy;
    if(Math.abs(u)>height/2+R||Math.abs(v)>depth/2+R)return;
    const ny=u-clamp(u,-height/2,height/2),nz=v-clamp(v,-depth/2,depth/2);
    contact(ctx,a,null,dx-clamp(dx,-width/2,width/2),c*ny-s*nz,s*ny+c*nz,R,0,0,0,kind);
  }
  const trackCos=1/Math.hypot(1,.11),trackSin=.11*trackCos;
  const lane=[[0,-3,79,36,6,192],[-16,10,79,4,20,192],[16,10,79,4,20,192],
    [0,10,-15,30,20,4],[0,10,175,30,20,4],[0,24,55,31,2,64]];
  const rails=[[-119,113,0,20,48,216],[119,113,-27,20,48,162],
    [0,114.5,-114,258,47,10],[0,114.5,114,258,47,10],
    [135,125,58,54,11,4],[135,125,104,54,11,4],[161,125,81,4,11,43]];
  const hole=13.2,tubeBottom=70;
  function surroundings(ctx,a){
    if(a.y>78){
      for(const panel of rails)box(ctx,a,...panel,0,'rim');
      box(ctx,a,0,86,0,260,6,218);
    }
    if(a.x>97&&a.z>45){
      const dx=a.x-143,dz=a.z-81,r=Math.hypot(dx,dz);
      // A circular hole through the flat lip and a hollow vertical sleeve.
      if(r<hole){
        // With radial clearance the sphere cannot touch the sleeve or lip.
        if(r>=hole-R){
          const k=1-hole/r;
          contact(ctx,a,null,k*dx,a.y-clamp(a.y,tubeBottom,120),k*dz,R);
        }
      }else{
        box(ctx,a,135,115.5,81,54,9,50);
        if(a.y<111){
          const k=1-hole/r;
          contact(ctx,a,null,k*dx,a.y-clamp(a.y,tubeBottom,111),k*dz,R);
        }
      }
      for(const [x,y,z,b,h,d] of lane)
        box(ctx,a,143+x,43+trackCos*y-trackSin*z,81+trackSin*y+trackCos*z,b,h,d,1);
    }
    // A catch plane represents the tabletop below the case.
    if(a.y<R-45)contact(ctx,a,null,0,a.y+45,0,R);
  }
  function updateSurfaces(w,h,keys){
    return cells.map(c=>{
      const m=c.driver,turn=c.lift?0:keys[m];
      const yaw=P.angle(w.home[c.i])-turn*Math.PI/2;
      return {...c,cos:Math.cos(yaw),sin:Math.sin(yaw),top:P.level(c.i,h),
        speed:c.lift?(h-w.h)*22*hz:0,omega:c.lift?0:-(turn-w.keys[m])*Math.PI/2*hz};
    });
  }
  // Only the actuator is prescribed. A hold stops the lift, never the balls.
  function actuate(w,key,stroke=.24,hold=false){
    if(w.motor)return;
    w.quiet=0;
    if(key==='step'){
      w.motor={key,n:0,rise:Math.round(stroke*hz),wait:Math.round(.48*hz),down:w.held,hold};
    }else{
      const k=P.lines.findIndex(l=>l.key===key);
      w.motor={key,n:0,k,from:w.keys[k],ticks:Math.round(.27*hz)};
    }
  }
  function advance(w){
    const m=w.motor;
    if(!m){tick(w);return}
    const n=++m.n;
    if(m.key!=='step'){
      const keys=w.keys.slice();
      keys[m.k]=m.from+(1-2*m.from)*P.ease(n/m.ticks);
      tick(w,w.h,keys);
      if(n===m.ticks)w.motor=null;
    }else{
      const descent=m.down?0:m.rise+m.wait;
      const h=m.down||n>descent?1-P.ease((n-descent)/m.rise):P.ease(n/m.rise);
      tick(w,h);
      w.index=P.ease(((n-descent)/m.rise-.5)*2);
      if(!m.down&&m.hold&&n===m.rise){
        w.held=true;w.motor=null;
      }else if(n===descent+m.rise){
        w.held=false;w.motor=null;w.count++;w.index=0;
      }
    }
  }
  function tick(w,h=w.h,keys=w.keys){
    const ctx={cs:[],w},surfaces=updateSurfaces(w,h,keys);
    const balls=w.balls;
    for(const a of balls)integrate(a);
    for(let i=0;i<balls.length;i++){
      const a=balls[i];
      for(const tile of surfaces)cap(ctx,a,tile);
      surroundings(ctx,a);
      for(let j=0;j<i;j++){
        const b=balls[j];
        contact(ctx,a,b,a.x-b.x,a.y-b.y,a.z-b.z,2*R);
      }
    }
    for(let k=0;k<10;k++)for(const c of ctx.cs)solve(c);
    for(const c of ctx.cs)correct(c,w.material.roll);
    for(const a of balls){
      if(!a.home&&a.y<85&&a.y>70&&sq(a.x-143)+sq(a.z-81)<sq(hole))a.home=true;
    }
    w.quiet=balls.every(a=>a.vx*a.vx+a.vy*a.vy+a.vz*a.vz<1 && R*Math.hypot(a.wx,a.wy,a.wz)<1)?w.quiet+1:0;
    w.h=h;w.keys=keys;w.seconds+=dt;
  }
  return {create,actuate,advance,tick,hz,R,g,presets,sphere,rails,lane,tubeBottom,hole};
}
if(typeof module!=='undefined')module.exports=createPhysics;
