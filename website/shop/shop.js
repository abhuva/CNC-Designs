const el=id=>document.getElementById(id);
const panel=el('panel'), nav=document.querySelector('nav');
const arrow='<svg><use href="#arrow"/></svg>';
const euro=n=>'€'+n;
const cost=n=>n?'+'+euro(n):'Included';
const keys=Object.keys(products);
const storage='eigenarts.lanes.preview.1';
const selection=Object.fromEntries(keys.map(k=>[k,base(k)]));
let items=[],pick=null,edit=-1,focus='whole',page='home';
const valid=p=>p&&keys.includes(p.kind)&&(isBoard(p)||Object.hasOwn(coats,p.coat)&&Object.hasOwn(marks,p.mark)
  &&Object.hasOwn(shades,p.shade)&&typeof p.smooth==='boolean'&&typeof p.magnet==='boolean');
try{
  const saved=JSON.parse(localStorage.getItem(storage));
  if(Array.isArray(saved))items=saved.filter(valid);
}catch{}
function save(){
  el('count').textContent=items.length;
  try{localStorage.setItem(storage,JSON.stringify(items))}catch{}
}
save();
nav.innerHTML=['home',...keys].map(k=>`<a href="#${k}">${products[k]?.name||'Collection'}</a>`).join('');
el('boardPrice').textContent=euro(products.board.price);
el('shelf').innerHTML=keys.filter(k=>k!=='board').map((k,i)=>{
  const p=products[k];
  return `<a href="#${k}" class="tile"><div class="photo" style="--tone:${p.tone}"><span>0${i+1}</span><img src="${k}.webp" alt=""></div>
    <div class="row"><h3>${p.name}</h3>${arrow}</div><p>From ${euro(p.price)}</p></a>`;
}).join('');
const viewer = mountViewer(models,{title:'EigenArts',preserveDrawingBuffer:true},collectionModel);
const controls=(values,priceMap,key,label)=>`<div class="group"><h3>${label}</h3><div class="${key==='coat'?'choices':'marks'}">
  ${Object.entries(values).map(([v,text])=>`<button class="pick" data-key="${key}" data-val="${v}" aria-pressed="${String(pick[key])===v}">${text}<span>${cost(priceMap[v])}</span></button>`).join('')}</div></div>`;
function option(key,label,note){
  return `<div class="parts"><div><b>${label}</b><span>${note}</span></div>+${euro(charges[key])}
    <button class="switch" aria-label="${label}" aria-pressed="${pick[key]}" data-key="${key}"></button></div>`;
}
const connections={false:'Cord only',true:'Cord + magnets'};
const preview='Example prices for the design preview. No orders or payments.';
const back='<a class="back" href="#collection">← Board and lanes</a>';
const workshop='<a class="workshopLink" href="#workshop">How I make the boards and price them '+arrow+'</a>';
function product(){
  const p=products[pick.kind];
  panel.innerHTML=back+`<div class="row"><h1>${p.name}</h1><div aria-live="polite" class="price">${euro(price(pick))}</div></div>
    <p class="desc">${p.desc}</p>`;
  panel.innerHTML+=isBoard(pick)?`
    <div class="parts"><div><b>Compact v1.0 · Five lanes · 960 × ${models.board.width} mm</b><span>Two layers of 12 mm plywood with a sage green spray finish.</span></div></div>
    <div class="parts"><div><b>Four screw-on rubber feet</b><span>The feet lift the board 15 mm above the table.</span></div></div>
    <div class="parts"><div><b>Standalone board</b><span>The Juggleboard sits separately from the modular lanes. It has no cord holes or magnets.</span></div></div>
    <small>Based on Craig Quat’s Juggleboard. The example price covers the board alone. The five 80 mm balls shown here are for illustration.</small>`
    :`${controls(coats,charges.coat,'coat','Wood finish')}
    ${pick.coat==='colour'?`<div class="colors">${Object.entries(shades).map(([name,value])=>`<button style="--tone:${value}" data-key="shade" data-val="${name}" title="${name}" aria-label="${name}" aria-pressed="${pick.shade===name}"></button>`).join('')}<small>${pick.shade}</small></div>`:''}
    ${controls(marks,charges.mark,'mark','EigenArts mark')}
    ${option('smooth','Rounded edges',pick.kind==='track'?'6 mm roundover on the top sheet only.':'Round over the exposed rim.')}
    ${controls(connections,{false:0,true:charges.magnet},'magnet','Connection')}
    <small>Two cords join the whole row. Magnets add a pull between neighbouring lanes that both have them.</small>`;
  panel.innerHTML+=`
    <button class="primary" data-op="add">${edit>=0?'Update lane':'Add to my set'} · ${euro(price(pick))}${arrow}</button>
    <small>${preview}</small>`+workshop;
}
function description(o){
  if(isBoard(o))return 'Compact v1.0 · Five lanes · Sage green · Four rubber feet · Balls excluded';
  return [o.coat==='colour'?o.shade+' varnish':coats[o.coat],o.smooth?'Rounded edges':'Square edges',
    o.mark==='none'?'No logo':marks[o.mark]+' logo',connections[o.magnet]].join(' · ');
}
const total=()=>items.reduce((s,item)=>s+price(item),0);
function setPage(){
  panel.innerHTML=back+'<h1>My set</h1>';
  if(!items.length){
    panel.innerHTML+='<p class="desc">Choose a standalone Juggleboard or put together a row of modular lanes.</p><a class="primary" href="#collection">Board and lanes '+arrow+'</a>';
    return;
  }
  const boards=items.filter(isBoard).length,lanes=items.length-boards;
  const summary=[lanes&&`${lanes} modular ${lanes===1?'lane':'lanes'} · ${lanes*120} mm across, plus 6 mm for the outside tabs.`,
    boards&&`${boards} standalone Juggleboard${boards===1?'':'s'} · ${models.board.width} mm each, separate from the cord system.`].filter(Boolean);
  panel.innerHTML+=`<p class="desc">${summary.join('<br>')}</p>`+
    items.map((o,i)=>`<div class="saved"><div class="row"><h3>${i+1}. ${products[o.kind].name}</h3><b>${euro(price(o))}</b></div>
      <p>${description(o)}</p><div data-index="${i}">${isBoard(o)?'':'<button data-op="edit">Edit</button>'}<button data-op="copy">Duplicate</button>${i&&!isBoard(o)?'<button data-op="up">Move up</button>':''}<button data-op="remove">Remove</button></div></div>`).join('')+
    `<div class="row sum"><b>Example total</b><b>${euro(total())}</b></div>
     <a class="primary" href="#collection">Add a board or lane ${arrow}</a>
     <button class="back" data-op="download">Save my set as a text file ↓</button><small>${preview}</small>`;
}
const sets={whole:'Mixed finishes',natural:'Oiled wood',colour:'Colour'};
function arranged(){
  if(page==='set'&&items.length)return items;
  if(pick)return [pick];
  return examples.map((o,i)=>focus==='natural'?base(o.kind):focus==='colour'?
    {...o,coat:'colour',shade:['Butter','Sky','Coral','Sage'][i]}:o);
}
function display(fresh=true){
  const boardsOnly=pick?isBoard(pick):page==='set'&&items.length&&items.every(isBoard);
  const sections=page==='home'?sets:boardsOnly?{whole:'Full board',feet:'Underside'}:pick?{whole:'Full lane',mark:'Logo detail',inside:'Inside',wrap:'Cord wrap'}:{whole:'Together',inside:'Inside',wrap:'Cord wrap'};
  el('views').innerHTML=Object.entries(sections).map(([v,title])=>
    `<button data-focus="${v}" aria-pressed="${v===focus}">${title}</button>`).join('');
  if(!viewer){
    el('offline').hidden=false;
    panel.hidden=true;
    el('fallback').src=boardsOnly?'board.webp':pick?pick.kind+'.webp':'set.webp';
    el('fallback').alt=boardsOnly?'Juggleboard':pick?products[pick.kind].name:'Four lanes';
    el('views').hidden=true;return;
  }
  viewer.project.show(arranged(),page==='home'?'whole':focus,fresh);
}
function route(){
  const [key,id]=location.hash.slice(1).split('/');
  page=keys.includes(key)||key==='set'?key:'home';
  edit=page!=='board'&&id!=null&&items[+id]?.kind===page?+id:-1;
  focus='whole';pick=keys.includes(page)?edit<0?selection[page]:{...items[edit]}:null;
  document.body.dataset.view=page==='home'?'home':pick?'product':'set';
  document.title=(pick?products[page].name:page==='home'?'Juggleboard and wooden lanes':'My set')+' · EigenArts';
  document.querySelector('.intro').hidden=el('collection').hidden=page!=='home';
  panel.hidden=page==='home';
  for(const a of nav.children){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  if(pick)product();
  if(page==='set')setPage();
  display();
  if(key==='collection'||key==='workshop')el(key).scrollIntoView();else window.scrollTo(0,0);
}
el('views').onclick=e=>{
  const button=e.target.closest('button');
  if(!button)return;
  focus=button.dataset.focus;display();
  el('views').querySelector('[aria-pressed=true]').focus({preventScroll:true});
};
panel.onclick=e=>{
  const button=e.target.closest('button');
  if(!button)return;
  const {key,val,op}=button.dataset;
  if(key){
    pick[key]=key==='magnet'?val==='true':val??!pick[key];
    product();
    const selector='[data-key="'+key+'"]'+(val?'[data-val="'+val+'"]':'');
    panel.querySelector(selector).focus({preventScroll:true});
    display(false);return;
  }
  if(op==='add'){
    if(edit<0)items.push({...pick});else items[edit]={...pick};
    items.sort((a,b)=>Number(isBoard(a))-Number(isBoard(b)));
    save();location.hash='set';return;
  }
  if(op==='download'){
    const text=['EigenArts · Design preview','',...items.map((o,i)=>`${i+1}. ${products[o.kind].name} · ${description(o)} · ${euro(price(o))}`),'','Example total '+euro(total()),preview].join('\n');
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
    a.download='EigenArts-set.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);return;
  }
  const i=+button.parentNode.dataset.index;
  if(op==='edit'){location.hash=items[i].kind+'/'+i;return}
  if(op==='remove')items.splice(i,1);
  if(op==='copy')items.splice(i+1,0,{...items[i]});
  if(op==='up')[items[i-1],items[i]]=[items[i],items[i-1]];
  focus='whole';save();setPage();display();
  const next=op==='up'?i-1:op==='copy'?i+1:Math.min(i,items.length-1);
  const row=panel.querySelector('[data-index="'+next+'"]');
  const target=row?.querySelector('[data-op="'+op+'"]')||row?.querySelector('button')||panel.querySelector('a.primary');
  target.focus();
};
window.addEventListener('hashchange',route);
route();
