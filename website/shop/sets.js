// The link stores choices in a fixed order. Prices always come from products.js.
const limit=48;
const fields = {
  kind:['track','curve','domino','pendulum','board'],
  coat:['oil','clear','colour','spray'],
  shade:['Sage','Butter','Sky','Coral','Cream'],
  mark:['none','paint','laser','engraved'],
  smooth:[false,true],
  magnet:[false,true],
  support:['feet','plywood']
};
const optionKeys = o=>['kind','coat','shade','mark','smooth',isBoard(o)?'support':'magnet'];
function encodeSet(row){
  return row.map(o=>optionKeys(o).map(k=>fields[k].indexOf(o[k])).join('')).join('');
}
function decodeSet(code){
  if(!code||code.length>6*limit||!/^([0-4][0-3][0-4][0-3][01][01])+$/.test(code))return null;
  const row=code.match(/.{6}/g).map(digits=>{
    const item=base(fields.kind[digits[0]]);
    optionKeys(item).forEach((key,i)=>item[key]=fields[key][digits[i]]);
    return restore(item);
  });
  return row.every(Boolean)?row:null;
}
const de=new URLSearchParams(location.search).get('lang')==='de';
const tr=(a,b)=>de?b:a;
const siteRoot=new URL(document.body.dataset.root,location.href);
const media=document.body.dataset.media;
const learnURL=new URL(tr('learn/','spielen/'),siteRoot);
const projectInfo={
  board:['juggleboard','Juggleboard/Juggleboard-v2.0'],
  track:['cord-tracks','Cord-Tracks/Cord-Tracks'],
  curve:['cord-curved-tracks','Cord-Curved-Tracks/Cord-Curved-Tracks'],
  domino:['cord-domino','Cord-Domino/Cord-Domino'],
  pendulum:['cord-pendulum','Cord-Pendulum/Cord-Pendulum']
};
const gameById=id=>games.find(g=>g.id===id);
const contact='Marc.bielert@eigenarts-halle.de';
const gameTitle=g=>tr(g.title,g.de?.[0]??g.title);
const firstMove=g=>tr(g.start,g.de?.[3]??g.start);
function fitsGame(g,row){
  if(row.some(isBoard)&&g.needs.every(k=>k==='track'))return true;
  const available=row.map(o=>o.kind);
  return g.needs.every(k=>{
    const i=available.indexOf(k);
    if(i<0)return false;
    available.splice(i,1);
    return true;
  });
}
function ideas(row){
  const matches=games.filter(g=>fitsGame(g,row)).sort((a,b)=>b.needs.length-a.needs.length);
  if(!matches.length)return '';
  return `<div class="ideas"><h3>${tr('Try a game','Spielidee')}</h3>${matches.map((g,i)=>
    `<details ${i?'':'open'}><summary>${gameTitle(g)}</summary><p>${firstMove(g)}</p>
     <a href="${learnURL}#${g.id}">${tr('Try a variation','Eine Variante')} →</a></details>`).join('')}</div>`;
}
const extraRecipes={
  all:{needs:['track','curve','domino','pendulum'],title:tr('All four movements','Alle vier Bewegungen'),start:tr('Choose a movement and let your partner answer on a different lane.','Wähle eine Bewegung. Dein Gegenüber antwortet auf einer anderen Bahn.')},
  stations:{needs:['track','track','domino','curve','pendulum'],title:tr('Same five pieces','Dieselben fünf Teile'),start:tr('Try the row together, then split it between three tables.','Probiert alle fünf zusammen aus und verteilt sie dann auf drei Tische.')}
};
const recipe=id=>Object.hasOwn(extraRecipes,id)?extraRecipes[id]:gameById(id);
const pieces=id=>recipe(id).needs.map(base);
const rowPrice=row=>euro(row.reduce((n,o)=>n+price(o),0));
const listPieces=row=>[...new Set(row.map(o=>o.kind))].map(k=>{
  const n=row.filter(o=>o.kind===k).length;
  return (n>1?n+' × ':'')+products[k].name;
}).join(' + ');
function renderRecipes(){
  el('recipes').innerHTML=['three','echo','trio','all','five'].map(id=>{
    const g=recipe(id),row=pieces(id);
    return `<a href="#try-${id}" class="recipe"><div class="mini"><img alt="" src="${media}${id==='five'?'board':id}.webp"></div>
      <h3>${gameTitle(g)}</h3><span>${listPieces(row)}</span><b>${rowPrice(row)} <span>→</span></b></a>`;
  }).join('');
  el('stationMap').innerHTML=['stations','duo','domino','swing'].map((key,i)=>
    `<img alt="" src="${media}${key}.webp" class="${i?'separate':'joined'}">`).join('');
  for(const button of document.querySelectorAll('[data-layout]'))button.onclick=()=>{
    el('stationMap').classList.toggle('split',button.dataset.layout==='split');
    for(const other of document.querySelectorAll('[data-layout]'))other.setAttribute('aria-pressed',String(other===button));
  };
}
function dimensions(row){
  const boards=row.filter(isBoard).length,n=row.length-boards;
  return [n&&tr(`${n} modular ${n===1?'lane':'lanes'} · 960 × ${n*120} mm across, plus 6 mm for the outside tabs.`,
    `${n} ${n===1?'Bahn':'Bahnen'} · 960 × ${n*120} mm, plus 6 mm für die äußeren Laschen.`),
    boards&&tr(`${boards} standalone Juggleboard${boards===1?'':'s'} · 960 × ${models.board.width} mm each, separate from the cord system.`,
      `${boards} Juggleboard · je 960 × ${models.board.width} mm, separat ohne Schnur.`)].filter(Boolean).join('<br>');
}
function contents(row){
  const notes=[];
  if(row.some(o=>!isBoard(o)))notes.push(tr('Two cords for the row. The cord joint is an untested workshop study for adults.','Zwei Schnüre für die Reihe. Die Verbindung ist ein ungetesteter Entwurf für Erwachsene.'));
  if(row.some(o=>['board','track','curve'].includes(o.kind)))notes.push(tr('Loose 80 mm balls are shown for scale and excluded from this estimate.','Die losen 80-mm-Bälle dienen der Ansicht und sind im Beispielpreis nicht enthalten.'));
  return notes.join(' ');
}
function seamNote(row){
  const lanes=row.filter(o=>!isBoard(o));
  const seams=[];
  lanes.forEach((lane,i)=>{
    if(i&&lane.magnet!==lanes[i-1].magnet)seams.push(i+'–'+(i+1));
  });
  if(lanes.length===1&&lanes[0].magnet)return tr('One magnetic lane needs a magnetic neighbour to connect.','Für die Magnetverbindung brauchst du eine zweite Magnetbahn.');
  return seams.length?tr('Unmatched magnets at joints ','Nur Schnur an den Übergängen ')+seams.join(', ')+tr('. Magnets need a matching neighbour.','. Beide Seiten brauchen Magnete.'):'';
}
function shareURL(row){
  // Keep larger legacy sets editable, but never export a link we cannot reopen.
  if(!row.length||row.length>limit)return null;
  const url=new URL('workshop/',siteRoot);
  if(de)url.search='?lang=de';
  url.hash='s1-'+encodeSet(row);
  return url.href;
}
function qr(url){
  const code=qrcode(0,'M');
  code.addData(url);
  code.make();
  return code.createSvgTag({cellSize:4,margin:16,scalable:true});
}
function showLink(){
  const url=shareURL(items);
  if(!url)return;
  const target=el('shareTools');
  target.hidden=false;
  target.innerHTML=`<div class="qr">${qr(url)}</div><label>${tr('Link to this set','Link zum Set')}<input readonly></label>
    <button class="workshopLink" data-op="copyLink">${tr('Copy link','Link kopieren')}</button><small role="status"></small>`;
  target.querySelector('input').value=url;
  target.querySelector('input').select();
  if(['127.0.0.1','localhost','[::1]'].includes(location.hostname))
    target.querySelector('small').textContent=tr('Local preview. This link opens on this computer only.','Lokale Vorschau. Dieser Link funktioniert nur auf diesem Rechner.');
}
async function copyLink(){
  const input=el('shareTools').querySelector('input');
  input.select();
  try{
    await navigator.clipboard.writeText(input.value);
    el('shareTools').querySelector('small').textContent=tr('Link copied.','Link kopiert.');
  }catch{
    el('shareTools').querySelector('small').textContent=tr('Copy the selected link.','Kopiere den ausgewählten Link.');
  }
}
function printSet(){
  const url=shareURL(items),sheet=el('sheet');
  if(viewer){
    viewer.project.show(items,'whole');
    viewer.renderer.render(viewer.scene,viewer.camera);
  }
  const game=games.filter(g=>fitsGame(g,items)).sort((a,b)=>b.needs.length-a.needs.length)[0];
  sheet.innerHTML=`<div class="row"><h1>EigenArts · ${tr('My set','Mein Set')}</h1>${url?`<div class="qr">${qr(url)}</div>`:''}</div>
    <p>Marc Bielert · Halle · ${contact}<br>${preview}</p>
    ${viewer?`<img class="summaryImage" alt="" src="${viewer.canvas.toDataURL()}">`:''}
    <p>${dimensions(items)}</p><p>${contents(items)}</p><p>${seamNote(items)}</p>
    <table><tbody>${items.map((o,i)=>`<tr><th>${i+1}. ${products[o.kind].name}</th><td>${description(o)}</td><td>${euro(price(o))}</td></tr>`).join('')}</tbody></table>
    <h2>${tr('Example total','Beispielpreis')} ${rowPrice(items)}</h2>
    ${game?`<p><b>${gameTitle(game)}</b> · ${firstMove(game)}</p>`:''}
    ${url?`<p><a>${tr('Open this setup','Aufbau öffnen')}</a> · ${url}</p>`:''}`;
  if(url)sheet.querySelector('a').href=url;
  sheet.hidden=false;
  const image=sheet.querySelector('img');
  const present=()=>{window.print();sheet.hidden=true};
  if(image)image.decode().then(present, present);else present();
}
