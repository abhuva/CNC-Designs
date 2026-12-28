// x runs left to right, z towards the hands. Directions clockwise from north.
const Puzzle=(()=>{
  const point=i=>[(i%4-1.5)*54,((i>>2)-1.5)*54];
  const unit=[[0,-1],[1,0],[0,1],[-1,0]];
  const angle=d=>Math.PI*(1-d/2);
  const surface=(x,z)=>4.5*(x/26)**2-4*z/26;
  const name=i=>'ABCD'[i%4]+(1+(i>>2));
  const lift=i=>!!((i+(i>>2))&1);
  const level=(i,h)=>lift(i)?116+22*h:127;
  const lines=[
    {key:'d',cells:[0,5],turn:1,x:-108,z:157,color:'#8870ab'},
    {key:'f',cells:[8,13],turn:1,x:-68,z:163,color:'#c85a38'},
    {key:'j',cells:[10,15],turn:1,x:68,z:163,color:'#407da2'},
    {key:'k',cells:[2,7],turn:1,x:108,z:157,color:'#d49b31'}
  ];
  const lifts=Array.from({length:16},(_,i)=>i).filter(lift);
  const arrows='↑→↓←';
  const cards=[
    {"title":"First drop","home":[1,3,2,3,1,1,2,3,0,2,3,0,0,0,1,0],"balls":[9]},
    {"title":"Two lanes","home":[1,2,2,2,0,1,0,3,0,2,1,3,0,0,1,0],"balls":[3,11]},
    {"title":"The crossing","home":[1,3,2,2,1,2,0,2,1,3,2,3,1,0,1,0],"balls":[3,6,12]},
    {"title":"Four corners","home":[1,3,2,2,2,1,0,2,1,0,2,3,1,0,1,0],"balls":[3,9,11,12]},
    {"title":"Carry the ten","home":[1,2,2,3,0,0,1,2,0,3,2,3,1,3,1,0],"balls":[1,3,9,11,12,14]},
    {"title":"Last call","home":[1,3,1,2,2,1,0,2,0,0,2,3,1,0,1,0],"balls":[1,3,4,6,9,11,12]}
  ];
  function encode(card){return card.home.join('')+'-'+card.balls.map(i=>i.toString(16)).join('')}
  function decode(code){
    if(!/^[0-3]{16}-[0-9a-f]{1,8}$/.test(code))return null;
    const home=Array.from(code.slice(0,16),Number),balls=Array.from(code.slice(17),s=>parseInt(s,16));
    if(new Set(balls).size!==balls.length)return null;
    return {title:'My layout',home,balls};
  }
  const clamp=t=>Math.max(0,Math.min(1,t));
  const ease=t=>clamp(t)**2*(3-2*clamp(t));
  // Each number is one tooth. The transfer advances once at the rollover.
  const teeth=(count,u=0)=>[Math.floor(count/10)+(count%10===9?u:0),count+u];
  // 15 mm straight stroke. Each transverse slot takes up the lateral sweep.
  const half=7.5,R=half*Math.SQRT2;
  function slider(n,value){
    const {cells,x,turn}=lines[n],side=Math.sign(x);
    const a=turn*(value-.5)*Math.PI/2;
    const dx=side*R*Math.cos(a),dz=side*R*Math.sin(a);
    const pins=cells.map(i=>{const [cx,cz]=point(i);return [cx+dx,cz+dz]});
    return {pins,dz,angle:-Math.asin(dz/26),spin:-turn*value*Math.PI/2};
  }
  // A single beam below the deck, inclined at rest. The hole positions are
  // horizontal distances from the centre post with the plate down.
  const beam={span:186,holes:[96,107,118],low:-31,high:-9,radius:7,stem:8,bore:11};
  const slope=(beam.high-beam.low)/beam.span;
  const scale=Math.hypot(1,slope);
  const seat=p=>beam.low+p*slope;
  const postLength=50-beam.low-beam.radius;
  const keyLength=50-beam.high-beam.radius;
  function lever(h,p=beam.holes[1]){
    const arm=beam.span-p,py=seat(p);
    const a=Math.asin((22*h/p-slope)/scale);
    const at=d=>[py-d*scale*Math.sin(a),p+d*scale*Math.cos(a)];
    const roller=at(-p),key=at(arm);
    const base=roller[0]+beam.radius+postLength;
    const bar=key[0]+beam.radius+keyLength;
    return {a,py,roller,key,base,bar,travel:50-bar,force:p/arm};
  }
  return {point,unit,angle,surface,name,lift,level,lines,lifts,cards,encode,decode,arrows,clamp,ease,teeth,slider,beam,scale,seat,postLength,keyLength,lever};
})();
if(typeof module!=='undefined')module.exports=Puzzle;
