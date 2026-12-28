const assert=require('node:assert/strict');
const P=require('./mechanism.js');
const F=require('./physics.js')(P);
const near=(x,y,tol=1e-6)=>assert.ok(Math.abs(x-y)<tol,x+' versus '+y);
function setup(n=0,material='glass'){
  const c=P.cards[n];
  return F.create(c.home,c.balls,material);
}
function idle(w,seconds=2){
  for(let n=0;n<seconds*F.hz&&w.quiet<90;n++)F.advance(w);
}
function push(w,key='step',duration=.24,hold=false){
  F.actuate(w,key,duration,hold);
  for(let tick=0;w.motor;tick++){
    assert.ok(tick<2*F.hz);F.advance(w);
    for(const a of w.balls)assert.ok(Number.isFinite(a.x+a.y+a.z+a.vx+a.vy+a.vz));
  }
}
// Free fall, a table bounce, and an isolated equal-mass collision.
{
  const w=setup(),a=F.sphere(300,100,0);
  w.balls=[a];
  for(let i=0;i<60;i++)F.tick(w);
  near(a.vy,-981);near(a.y,100-49.05,1);
  a.y=-34.9;a.vy=-100;
  F.tick(w);near(a.vy,(100+F.g/F.hz)*w.material.bounce);
  const b=F.sphere(319.99,90,0);
  a.y=90;a.vy=0;a.vx=100;b.vx=-100;w.balls.push(b);
  F.tick(w);
  near(a.vx+b.vx,0);near(b.vx-a.vx,200*w.material.pair);assert.equal(w.impacts,1);
}
// Compare rolling to g sin(theta)/(1+I/mr²), then remove friction to get sliding.
{
  const w=setup(),a=w.balls[0],s=4/26,den=Math.hypot(s,1);
  a.y=116+10*den;
  w.material.roll=0;
  const slide=structuredClone(w);slide.material.mu=0;
  for(let n=0;n<60;n++){F.tick(w);F.tick(slide)}
  near(a.vz,F.g*.1*s/(1+s*s)/1.4,.4);
  near(10*a.wx,a.vz*den,.4);
  near(slide.balls[0].vz,1.4*a.vz,.4);near(slide.balls[0].wx,0);
  near(Math.hypot(...a.q),1);
}
// Play the three previously blocked second strokes. No solver or cell-to-cell
// move is provided to the physical engine.
for(let id=0;id<6;id++){
  const w=setup(id);idle(w);
  for(let k=0;k<2;k++){push(w);idle(w)}
  assert.equal(w.count,2);
  if(id>=3)assert.ok(w.impacts>0);
  for(let i=0;i<w.balls.length;i++){
    const a=w.balls[i];
    for(const b of w.balls.slice(0,i))assert.ok(Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z)>19.8);
  }
}
// A deliberate shared landing with no paper solution must also accept presses.
{
  const home=P.cards[0].home.slice();home[1]=3;home[4]=0;
  const w=F.create(home,[1,4]);idle(w);
  push(w,'step',.24,true);assert.ok(w.held);near(w.h,1);
  idle(w);assert.ok(w.impacts>0);
  push(w);idle(w);assert.equal(w.count,1);near(w.h,0);
  const replay=structuredClone(w);
  push(w);push(replay);assert.deepEqual(w,replay);
  assert.equal(w.count,2);
}
// The centreline is clear all the way through the sleeve. The lip must
// still deflect a ball whose edge overlaps the opening.
{
  const w=setup(),a=F.sphere(143,140,81);
  w.balls=[a];
  for(let n=0;n<73;n++)F.tick(w);
  near(a.vy,-73*F.g/F.hz);
  assert.ok(a.home && a.y<F.tubeBottom);
  const b=F.sphere(143-F.hole+2,130,81);
  w.balls=[b];
  for(let n=0;n<12;n++)F.tick(w);
  assert.ok(b.vx>0);
}
// The endpoint comes from rolling down a real tube and track, including bounce.
for(const material of Object.keys(F.presets)){
  const w=setup(0,material);idle(w);
  for(const key of ['f','step','j','step']){push(w,key);idle(w)}
  const a=w.balls[0];assert.ok(a.home&&a.z>225&&a.y<45);
}
const quick=setup(3),slow=setup(3);
idle(quick);idle(slow);push(quick,'step',.08);push(slow,'step',.48);
assert.ok(quick.balls.some((a,i)=>Math.abs(a.z-slow.balls[i].z)>1));
console.log('Free fall, bounce, rolling, slip, impacts, open-ended presses, replay, three finishes and lift speed passed.');
