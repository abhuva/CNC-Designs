// Idealised arrow puzzle for the printed cards only. No live motion uses this.
function paperRoutes(P){
  const {unit,lines,name}=P;
  const goal=16;
  const directions=(home,mask)=>{
    const dirs=home.slice();
    lines.forEach(({cells},n)=>{if(mask&(1<<n))for(const i of cells)dirs[i]=(dirs[i]+1)%4});
    return dirs;
  };
  function go(i,d){
    if(i===15&&d===1)return goal;
    const [dx,dz]=unit[d],x=i%4+dx,z=(i>>2)+dz;
    return x<0||x>3||z<0||z>3?-1:4*z+x;
  }
  function move(home,balls,mask){
    const dirs=directions(home,mask);
    let at=balls;
    const stages=[];
    for(let k=0;k<2;k++){
      const next=[];
      for(const i of at){
        const j=go(i,dirs[i]);
        if(j<0)return {error:name(i)+' points into the rim.'};
        if(next.includes(j))return {error:'Two marbles would meet at '+name(j)+'.'};
        next.push(j);
      }
      at=next;stages.push(at);
    }
    return {dirs,mid:stages[0],end:at,next:at.filter(i=>i!==goal)};
  }
  const keyOf=balls=>balls.reduce((m,i)=>m|(1<<i),0);
  // One edge costs one complete Step. Any pair can be set before each edge.
  // Marbles are interchangeable for the goal. There are only 256 occupancies.
  function solve(home,balls,mask=0){
    const seen=new Set([keyOf(balls)]),queue=[{balls,path:[]}];
    for(const node of queue){
      if(!node.balls.length)return node.path;
      for(let bits=0;bits<16;bits++){
        const set=bits^mask,{next}=move(home,node.balls,set);
        if(!next||seen.has(keyOf(next)))continue;
        seen.add(keyOf(next));queue.push({balls:next,path:node.path.concat(set)});
      }
    }
    return null;
  }
  const describe=mask=>lines.filter((_,i)=>mask&(1<<i)).map(l=>l.key.toUpperCase()).join(' ')||'Off';
  return {goal,go,directions,move,describe,solve};
}
if(typeof module!=='undefined')module.exports=paperRoutes;
