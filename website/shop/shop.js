const el=id=>document.getElementById(id);
const panel=el('panel'), nav=document.querySelector('nav');
const arrow='<svg><use href="#arrow"/></svg>';
const euro=n=>'€'+n;
const cost=n=>n?'+'+euro(n):'Included';
const keys=Object.keys(products);
const storage='eigenarts.lanes.preview.1';
const selection=Object.fromEntries(keys.map(k=>[k,base(k)]));
let trial=[],activity=null,items=[],pick=null,edit=-1,focus='whole',page='home';
function restore(p){
  if(!p||!keys.includes(p.kind))return null;
  // Older saved boards only recorded the base. Keep their sage spray finish.
  const item=base(p.kind);
  for(const key of optionKeys(item)){
    if(Object.hasOwn(p,key)){
      if(!fields[key].includes(p[key]))return null;
      item[key]=p[key];
    }
  }
  if(isBoard(item)){
    delete item.magnet;
    if(!Object.hasOwn(supports,item.support))return null;
  }else if(typeof item.magnet!=='boolean')return null;
  return Object.hasOwn(isBoard(item)?boardCoats:coats,item.coat)&&Object.hasOwn(marks,item.mark)
    &&Object.hasOwn(shades,item.shade)&&typeof item.smooth==='boolean'?item:null;
}
try{
  const saved=JSON.parse(localStorage.getItem(storage));
  if(Array.isArray(saved))items=saved.map(restore).filter(Boolean);
}catch{}
function save(){
  el('count').textContent=items.length;
  try{localStorage.setItem(storage,JSON.stringify(items))}catch{}
}
save();
renderRecipes();
const language=el('language');
language.textContent=tr('DE','EN');
language.lang=tr('de','en');
document.documentElement.lang=tr('en','de');
for(const a of document.querySelectorAll('.learnMore,#learnLink'))a.href=learnURL;
const labels={home:'Collection',features:'Build guide',set:'My set',trial:'Try a setup'};
nav.innerHTML=['home','features',...keys].map(k=>`<a href="#${k}">${products[k]?.name||labels[k]}</a>`).join('');
el('boardPrice').textContent=euro(products.board.price);
el('shelf').innerHTML=keys.filter(k=>k!=='board').map((k,i)=>{
  const p=products[k];
  return `<a href="#${k}" class="tile"><div class="photo" style="--tone:${p.tone}"><span>0${i+1} · ${p.verb}</span><img src="${media}${k}.webp" alt=""></div>
    <div class="row"><h3>${p.name}</h3>${arrow}</div><p>${p.desc}</p><p><b>${tr("From","Ab")} ${euro(p.price)}</b></p></a>`;
}).join('');
localise(nav);
const viewer = mountViewer(models,{title:'EigenArts',preserveDrawingBuffer:true},collectionModel);
if(!viewer)el('offline').querySelectorAll('a[href="Notes.html"]').forEach(a=>a.href=media+'Notes.html');
const controls=(values,priceMap,key,label)=>`<div class="group"><h3>${label}</h3><div class="${key==='coat'?'choices':'marks'}">
  ${Object.entries(values).map(([v,text])=>`<button class="pick" data-key="${key}" data-val="${v}" aria-pressed="${String(pick[key])===v}">${text}<span>${cost(priceMap[v])}</span></button>`).join('')}</div></div>`;
function option(key,label,note){
  return `<div class="parts"><div><b>${label}</b><span>${note}</span></div>+${euro(charges[key])}
    <button class="switch" aria-label="${label}" aria-pressed="${pick[key]}" data-key="${key}"></button></div>`;
}
const connections={false:'Cord only',true:'Cord + magnets'};
const preview=tr('Example prices for the design preview. No orders or payments.','Beispielpreise im Entwurf. Keine Bestellungen oder Zahlungen.');
const back='<a class="back" href="#collection">← Board and lanes</a>';
const workshop='<a class="workshopLink" href="#features">Compare build options '+arrow+'</a> <a class="workshopLink" href="#workshop">How I make the boards and price them '+arrow+'</a>';
function product(){
  const p=products[pick.kind];
  panel.innerHTML=back+`<div class="row"><h1>${p.name}</h1><div aria-live="polite" class="price">${euro(price(pick))}</div></div>
    <p class="desc">${p.desc}</p>`;
  const board=isBoard(pick);
  if(board)panel.innerHTML+=`
    <div class="parts"><div><b>Five lanes · 960 × ${models.board.width} mm</b><span>The rails sit 64 mm apart and curve into a pocket at each end.</span></div></div>
    ${controls(supports,charges.support,'support','Board base')}
    <p class="baseNote">${pick.support==='feet'?'Four screw-on rubber feet lift the board 15 mm above the table so the balls can settle in the pockets.':'I glue a third sheet underneath for a stiffer board. All five lanes stay open underneath. The board sits directly on the table.'}</p>
    `;
  panel.innerHTML+=board?`
    <small>This board stands on its own, without cords or magnets. Based on Craig Quat’s Juggleboard. The five 80 mm balls are shown for illustration and aren’t included.</small>`
    :`${controls(connections,{false:0,true:charges.magnet},'magnet','Connection')}
    <small>Two cords join the whole row. Magnets add a pull between neighbouring lanes that both have them.</small>`;
  panel.innerHTML+=`${controls(board?boardCoats:coats,charges.coat,'coat','Wood finish')}
    ${pick.coat==='colour'?`<div class="colors">${Object.entries(shades).map(([name,value])=>`<button style="--tone:${value}" data-key="shade" data-val="${name}" title="${name}" aria-label="${name}" aria-pressed="${pick.shade===name}"></button>`).join('')}<small>${pick.shade}</small></div>`:''}
    ${controls(marks,charges.mark,'mark',board?'EigenArts signature':'EigenArts mark')}
    ${option('smooth','Rounded edges',board||pick.kind==='track'?'6 mm roundover on the top sheet only.':'Round over the exposed rim.')}`;
  const [slug,zip]=projectInfo[pick.kind];
  panel.innerHTML+=`
    <button class="primary" data-op="add">${edit>=0?(isBoard(pick)?tr('Update board','Brett ändern'):tr('Update lane','Bahn ändern')):tr('Add to my set','Zum Set hinzufügen')} · ${euro(price(pick))}${arrow}</button>
    <small>${preview} ${board?'':contents([pick])}</small>
    ${ideas([pick])}
    <div class="make"><h3>${tr('Open drawings','Offene Zeichnungen')}</h3>
    <p>${tr('I share my source files under CC BY-SA 4.0. These are the reference drawings. Your finish and options do not change the files.', 'Meine Entwürfe stehen unter CC BY-SA 4.0. Deine Auswahl verändert die ursprünglichen Zeichnungen nicht.')}</p>
    <a href="${siteRoot}${slug}/">${tr('Sketchbook','Skizzenbuch')} →</a>
    <a download href="${siteRoot}files/${zip}.zip">${tr('Download ZIP','ZIP laden')} ↓</a></div>`+workshop;
}
function description(o){
  if(de){
    const details=[o.coat==='colour'?label(o.shade)+' lackiert':label(boardCoats[o.coat]),o.smooth?'Runde Kanten':'Gerade Kanten',
      o.mark==='none'?'Ohne Logo':label(marks[o.mark])];
    if(isBoard(o))return ['Fünf Bahnen',o.support==='plywood'?'Drei Lagen ohne Füße':'Zwei Lagen mit vier Gummifüßen',...details,'Ohne Bälle'].join(' · ');
    return [...details,label(connections[o.magnet])].join(' · ');
  }
  const details=[o.coat==='colour'?o.shade+' varnish':boardCoats[o.coat],o.smooth?'Rounded edges':'Square edges',
    o.mark==='none'?'No logo':marks[o.mark]+(isBoard(o)?' signature':' logo')];
  if(isBoard(o)){
    const support=o.support==='plywood'?'Three layers · No feet':'Two layers · Four rubber feet';
    return ['Five lanes',support,...details,'Balls excluded'].join(' · ');
  }
  return [...details,connections[o.magnet]].join(' · ');
}
const total=()=>items.reduce((s,item)=>s+price(item),0);
function setPage(){
  panel.innerHTML=back+'<h1>My set</h1>';
  if(!items.length){
    panel.innerHTML+='<p class="desc">Choose a standalone Juggleboard or put together a row of modular lanes.</p><a class="primary" href="#collection">Board and lanes '+arrow+'</a>';
    return;
  }
  const warning=seamNote(items);
  const url=shareURL(items);
  panel.innerHTML+=`<p class="desc">${dimensions(items)}</p><small>${contents(items)}</small>
    ${warning?`<p class="warning">${warning}</p>`:''}
    <div class="row sum"><b>${tr('Example total','Beispielpreis')}</b><b>${euro(total())}</b></div>
    ${url?'':`<p class="warning">${tr(`All your pieces are still here. Reduce the set to ${limit} pieces to share a link.`,`Alle Teile sind noch da. Für einen Link verkleinere das Set auf ${limit} Teile.`)}</p>`}
    <div class="demo">${url?`<button data-op="share">${tr('Share & QR','Link & QR')}</button>`:''}
      <button data-op="print">${tr('Print / PDF','Drucken / PDF')}</button></div><div id="shareTools" hidden></div>
    <small>${preview}</small>`+
    items.map((o,i)=>`<div class="saved"><div class="row"><h3>${i+1}. ${products[o.kind].name}</h3><b>${euro(price(o))}</b></div>
      <p>${description(o)}</p><div data-index="${i}"><button data-op="edit">Edit</button><button data-op="copy">Duplicate</button>${i&&!isBoard(o)?'<button data-op="up">Move up</button>':''}<button data-op="remove">Remove</button></div></div>`).join('')+
    `<a class="primary" href="#collection">Add a board or lane ${arrow}</a>
     <button class="back" data-op="download">Save my set as a text file ↓</button>
     ${url?`<a class="workshopLink" href="mailto:${contact}?subject=EigenArts&amp;body=${encodeURIComponent(url)}">${tr('Discuss this set with Marc','Marc zum Set schreiben')} ↗</a>
     <small>${tr('Opens your email app with this link.','Öffnet deine Mail-App mit dem Link.')}</small>`:''}
     ${ideas(items)}`;
  // Apply surface choices without changing supports, marks, magnets or edge profiles.
  if(items.length>1)panel.querySelectorAll('[data-index]').forEach((row,i)=>{
    const source=items[i];
    if(source.coat==='spray'&&!items.every(isBoard))return;
    const button=document.createElement('button');
    button.dataset.op='finish';
    button.textContent=tr('Use this finish on all','Oberfläche für alle');
    row.append(button);
  });
}
const sets={whole:tr('All four','Alle vier'),pair:tr('Play together','Zu zweit'),solo:tr('Play solo','Allein'),rhythm:tr('Change the rhythm','Rhythmus')};
const homeGames={pair:'echo',solo:'return',rhythm:'three'};
const originalPrompt=el('prompt').textContent;
function arranged(){
  if(page==='set')return items;
  if(page==='trial')return trial;
  if(pick)return [pick];
  if(focus==='whole')return examples;
  return pieces(homeGames[focus]).map((o,i)=>({...o,coat:'colour',shade:['Sage','Sky','Butter'][i]}));
}
function trialPage(){
  if(!trial.length){
    panel.innerHTML=back+'<h1>'+tr('This setup link is incomplete','Dieser Link ist unvollständig')+'</h1>';
    return;
  }
  const title=activity?gameTitle(activity):tr('Shared setup','Geteilter Aufbau');
  panel.innerHTML=back+`<h1>${title}</h1>
   <p class="desc">${activity?firstMove(activity):listPieces(trial)}</p>
   <p>${dimensions(trial)}</p>
   ${trial.map(o=>`<div class="saved"><div class="row"><b>${products[o.kind].name}</b><b>${euro(price(o))}</b></div><p>${description(o)}</p></div>`).join('')}
   <p class="warning">${seamNote(trial)}</p>
   <button class="primary" data-op="take">${tr('Add to my set','Zum Set hinzufügen')} · ${rowPrice(trial)} ${arrow}</button>
   <small>${preview} ${contents(trial)}</small>
   <small>${tr('You can edit each piece in My set. Your existing pieces stay there.','Du kannst jedes Teil im Set ändern. Vorhandene Teile bleiben erhalten.')}</small>${ideas(trial)}`;
}
function display(fresh=true){
  el('asShown').hidden=page!=='home'||focus!=='whole';
  el('asShown').textContent=tr('Add as shown','Wie gezeigt hinzufügen')+' · '+rowPrice(examples);
  if(page==='features')return showDemo();
  const row=arranged(),empty=!row.length;
  const boardsOnly=!empty&&row.every(isBoard);
  if(empty)focus='whole';
  if(page==='home'){
    const g=gameById(homeGames[focus]);
    el('prompt').textContent=g?firstMove(g):originalPrompt;
    const link=document.querySelector('.introLinks .primary');
    link.href=g?'#try-'+g.id:'#setups';
    if(g)link.dataset.add=focus;else delete link.dataset.add;
    link.firstChild.textContent=g?tr('Add these pieces','Zum Set')+' · '+rowPrice(row)+' ':tr('Try a setup ','Aufbau wählen ');
  }
  const sections=page==='home'?sets:boardsOnly?{whole:'Full board',...(pick?{mark:'Logo detail'}:{}),feet:'Underside'}:pick?{whole:'Full lane',mark:'Logo detail',inside:'Inside',wrap:'Cord wrap'}:{whole:'Together',inside:'Inside',wrap:'Cord wrap'};
  el('views').innerHTML=Object.entries(sections).map(([v,title])=>
    `<button data-focus="${v}" aria-pressed="${v===focus}">${title}</button>`).join('');
  localise(el('views'));
  localise(panel);
  if(!viewer){
    el('offline').hidden=false;

    const single=row.length===1?row[0].kind:null;
    const preset=Object.entries(extraRecipes).find(([,g])=>g===activity)?.[0]||activity?.id;
    const file=single||(['three','trio','echo','all','stations'].includes(preset)?preset:'set');
    el('fallback').src=media+file+'.webp';
    el('fallback').alt=single?products[single].name:tr('Example arrangement','Beispielaufbau');
    el('views').hidden=true;return;
  }
  el('views').hidden=empty;
  viewer.project.show(empty?examples:row,page==='home'?'whole':focus,fresh);
}
let demo='swing';
function showDemo(){
  const track=extras=>({...base('track'),...extras});
  const board=support=>[{...base('board'),support}];
  const row=kinds=>kinds.map((kind,i)=>({...base(kind),coat:'colour',shade:['Sage','Sky','Butter','Sky','Sage'][i]}));
  const options={
    swing:['Four straight tracks and a pendulum',row(['track','track','pendulum','track','track'])],
    return:['Three curves between two Domino lanes',row(['domino','curve','curve','curve','domino'])],
    cord:['Two cords through three tracks',[track(),track(),track()],'inside'],
    wrap:['A braided cord round the stick',[track(),track()],'wrap'],
    magnets:['Four magnet pairs along the joint',[track({magnet:true}),track({magnet:true})],'inside'],
    feet:['Two sheets on four rubber feet',board('feet'),'feet'],
    plywood:['Three sheets without feet',board('plywood'),'feet'],
    square:['Square upper edge',[track()],'mark'],
    round:['Rounded upper edge',[track({smooth:true})],'mark'],
    oil:['Oiled plywood',[track()]],
    clear:['Clear varnish',[track({coat:'clear'})]],
    colour:['Sage green varnish',[track({coat:'colour'})]]
  };
  const [caption,lanes,view='whole']=options[demo];
  el('demoCaption').textContent=label(caption);
  for(const button of el('features').querySelectorAll('[data-demo]')){
    button.setAttribute('aria-pressed',String(button.dataset.demo===demo));
  }
  el('addRow').hidden=lanes.length!==5;
  el('addRow').textContent=tr('Add five lanes','Fünf Bahnen hinzufügen')+' · '+rowPrice(lanes);
  el('addRow').onclick=()=>appendRow(lanes);
  if(viewer)viewer.project.show(lanes,view);
  else{
    el('features').querySelectorAll('.demo,#addRow').forEach(el=>el.hidden=true);
    el('demoCaption').hidden=true;
    el('fallback').src=media+'set.webp';
    el('fallback').alt='Four lanes';
  }
}
el('features').onclick=e=>{
  const button=e.target.closest('[data-demo]');
  if(!button)return;
  demo=button.dataset.demo;
  showDemo();
  if(!matchMedia('(min-width:761px), (min-height:680px)').matches)el('stage').scrollIntoView();
};
function appendRow(row){
  if(items.length+row.length>limit){
    window.alert(tr('Up to 48 pieces fit in a shared set.','Ein Set fasst bis zu 48 Teile.'));
    return;
  }
  items.push(...row.map(o=>({...o})));
  showSet();
}
el('asShown').onclick=()=>appendRow(examples);
document.querySelector('.introLinks .primary').onclick=e=>{
  if(e.currentTarget.dataset.add){e.preventDefault();appendRow(arranged())}
};
function showSet(){
  items.sort((a,b)=>Number(isBoard(a))-Number(isBoard(b)));
  save();location.hash='set';
}
function route(){
  const [key,id]=location.hash.slice(1).split('/');
  page=keys.includes(key)||key==='set'||key==='features'?key:'home';
  const url=new URL(location.href);
  if(de)url.searchParams.delete('lang');else url.searchParams.set('lang','de');
  language.href=url;
  if(key==='licence-and-credits'){location.replace(new URL('credits/',siteRoot));return}
  activity=null;trial=[];
  if(key.startsWith('try-')||key.startsWith('s1-')){
    page='trial';
    if(key.startsWith('try-')){
      activity=recipe(key.slice(4));
      if(activity)trial=pieces(key.slice(4));
    }else trial=decodeSet(key.slice(3))||[];
  }
  edit=id!=null&&items[+id]?.kind===page?+id:-1;
  focus='whole';pick=keys.includes(page)?edit<0?selection[page]:{...items[edit]}:null;
  document.body.dataset.view=pick?'product':page;
  document.title=(pick?products[page].name:page==='home'?tr('Juggleboard and wooden lanes','Juggleboard und Holzbahnen'):label(labels[page]))+' · EigenArts';
  document.querySelector('.intro').hidden=el('discover').hidden=el('collection').hidden=page!=='home';
  panel.hidden=page==='home'||page==='features';
  el('features').hidden=page!=='features';
  el('demoCaption').hidden=page!=='features';
  el('views').hidden=page==='features';
  for(const a of nav.children){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  if(pick)product();
  if(page==='set')setPage();
  if(page==='trial')trialPage();
  display();
  if(['collection','workshop','setups'].includes(key))el(key).scrollIntoView();else window.scrollTo(0,0);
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
  if(op==='take')return appendRow(trial);
  if(op==='share')return showLink();
  if(op==='copyLink')return copyLink();
  if(op==='print'){printSet();focus='whole';display();return}
  if(op==='add'){
    if(edit<0)return appendRow([pick]);
    items[edit]={...pick};
    showSet();return;
  }
  if(op==='download'){
    const text=[tr('EigenArts · Design preview','EigenArts · Entwurf'),'',...items.map((o,i)=>`${i+1}. ${products[o.kind].name} · ${description(o)} · ${euro(price(o))}`),'',tr('Example total ','Beispielpreis ')+euro(total()),dimensions(items).replaceAll('<br>','\n'),contents(items),seamNote(items),shareURL(items),preview].join('\n');
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
    a.download='EigenArts-set.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);return;
  }
  const i=+button.parentNode.dataset.index;
  if(op==='edit'){location.hash=items[i].kind+'/'+i;return}
  if(op==='remove')items.splice(i,1);
  if(op==='finish'){
    const {coat,shade}=items[i];
    for(const o of items)Object.assign(o,{coat,shade});
  }
  if(op==='copy'&&items.length>=limit)return appendRow([items[i]]);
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
