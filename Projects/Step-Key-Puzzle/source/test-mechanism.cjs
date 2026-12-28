const assert=require('node:assert/strict');
const geometry=require('./mechanism.js');
const P={...geometry,...require('./paper.js')(geometry)};
const near=(x,y)=>assert.ok(Math.abs(x-y)<1e-6);
assert.equal(P.lifts.length,8);
assert.deepEqual(P.lines.flatMap(l=>l.cells).sort((a,b)=>a-b),[0,2,5,7,8,10,13,15]);
for(let i=0;i<16;i++){
  for(let d=0;d<4;d++){
    const j=P.go(i,d);
    if(j===P.goal){assert.equal(i,15);assert.equal(d,1)}
    else if(j>=0){
      assert.notEqual(P.lift(i),P.lift(j));
      assert.equal(P.go(j,(d+2)%4),i);
    }
  }
  near(P.level(i,1)-P.level(i,0),P.lift(i)?22:0);
}
assert.deepEqual(P.decode('0000000000000000-1').balls,[1]);
assert.deepEqual(P.decode('0000000000000000-0').balls,[0]);
assert.equal(P.decode('bad'),null);
assert.equal(P.decode('0000000000000000-00'),null);
const two=P.cards[0].home.slice();
two[1]=0;assert.match(P.move(two,[1],0).error,/rim/);
two[1]=3;two[4]=0;assert.match(P.move(two,[1,4],0).error,/meet/);
for(const [n,c] of P.cards.entries()){
  const {home,balls}=c;
  assert.equal(P.encode(P.decode(P.encode(c))),P.encode(c));
  const path=P.solve(home,balls);
  assert.equal(path.length,[2,5,7,9,12,14][n]);
  const shorter=[];
  for(let i=0;i<16;i++){
    const h=home.slice();h[i]=(h[i]+1)%4;
    const alt=P.solve(h,balls);
    if(alt&&alt.length<path.length)shorter.push([P.name(i),alt.length]);
  }
  if(n===1)assert.deepEqual(shorter,[['D1',4]]);
  assert.equal(Math.min(path.length,...shorter.map(a=>a[1])),[2,4,6,6,9,9][n]);
  let at=balls;
  for(const mask of path){
    const run=P.move(home,at,mask);
    assert.ok(!run.error);
    assert.ok(run.mid.every(i=>!P.lift(i)));
    assert.ok(run.next.every(i=>P.lift(i)));
    assert.ok(at.length-run.next.length<=1);
    at=run.next;
  }
  assert.equal(at.length,0);
  for(let mask=0;mask<16;mask++){
    if(n){
      let b=balls;
      for(let k=0;k<256;k++){
        b=P.move(home,b,mask).next;
        if(!b)break;
        assert.ok(b.length,'A single setting solves '+c.title);
      }
    }
    for(let bits=0;bits<256;bits++){
      const b=P.lifts.filter((i,j)=>bits&(1<<j));
      const run=P.move(home,b,mask);
      if(run.error)continue;
      for(const row of [run.mid,run.end])assert.equal(new Set(row).size,b.length);
      for(const i of P.lifts)assert.equal(run.dirs[i],home[i]);
    }
  }
}
for(let n=0;n<100;n++)assert.deepEqual(P.teeth(n,1),P.teeth(n+1));
for(const p of P.beam.holes)for(let k=0;k<=200;k++){
  const h=k/200,l=P.lever(h,p);
  near(l.base,50+22*h);near(l.travel*l.force,22*h);
  assert.ok(Math.abs(l.roller[1])<.84 && Math.abs(l.key[1]-186)<.84);
  for(let n=0;n<4;n++){
    const {pins,dz,angle}=P.slider(n,h);
    near(-26*Math.sin(angle),dz);
    P.lines[n].cells.forEach((i,j)=>{
      const [x,z]=P.point(i);
      near(pins[j][1]-z,dz);
      assert.ok(Math.abs(pins[j][0]-x-Math.sign(P.lines[n].x)*9.05)+2.4<4.5);
    });
  }
}
console.log('Six solved cards, 24,576 occupancy and key settings, counter carry, three fulcrums passed.');
