// Only the finish picker owns the palette and the layout-to-colour mapping.
function createPicker($, groups, update) {
 // Ready-mixed shades sampled from the centre of HORNBACH's product swatches.
 // The last two columns link to the satin and gloss tins respectively.
 groups = {...groups};
 const mixing = {
   satin:'https://www.hornbach.de/conf/hornbach-pu-acryl-lack-seidenmatt-im-wunschfarbton-mischen-lassen-750-ml/10718382/',
   gloss:'https://www.hornbach.de/conf/hornbach-pu-acryl-lack-glaenzend-im-wunschfarbton-mischen-lassen-750-ml/10718376/'
 };
 const balls = ["#c32929","#01b949","#dede2e","#1c68ba","#f27327","#f44a66","#73de53","#019b83","#e5e5e5"];
 const names = ['Red','UV Green','UV Yellow','UV Blue','UV Orange','UV Pink','Phosphorescent','Teal','White'];
 const tints = 'Custom tint previews';
 groups[tints] = [
   ['sage','Sage · NCS S 1510-G20Y','#c0cfbe'],
   ['linden','Linden · NCS S 1010-G50Y','#d9dfc4'],
   ['mint','Mint · NCS S 2010-G10Y','#b2c4b5'],
   ['butter','Butter · NCS S 1015-Y10R','#ecd9ad'],
   ['straw','Straw · NCS S 1020-Y','#ead9a3'],
   ['custom','Pick a colour…',null]
 ];
 const paints = new Map(Object.values(groups).flat().map(row=>[row[0],row]));
 const defaults = {coat:'9001',outer:'5',inner:'3',middle:'1',ink:'stock',sheen:'satin'};
 const fields = Object.keys(defaults);
 const fill = (node,values) => values.forEach(([key,name])=>node.append(new Option(name,key)));
 for(const [name,rows] of Object.entries(groups)){
   const group=document.createElement('optgroup');
   group.label=name;
   fill(group,rows);
   $('coat').append(group);
 }
 fill($('ink'),[['stock','Enzianblau + Inesitorange'],['both','EigenArts · custom mix'],
   ['5010','Enzianblau'],['inesitorange','Inesitorange'],['9010','Reinweiß'],['9005','Tiefschwarz'],
   ['5022','Night blue · custom'],['2004','Pure orange · custom']]);
 for (const id of ['outer','inner','middle']) fill($(id),names.map((name,i)=>[i,name]));
 function pigments(id){
   if(id==='stock')return [paints.get('5010')[2],paints.get('inesitorange')[2]];
   const mix={'5022':'#222d5a','2004':'#ef591d'};
   if(id==='both')return [mix[5022],mix[2004]];
   const shade=mix[id]||paints.get(id)[2];
   return [shade,shade];
 }
 function mark(svg,id){
   const [blue,orange]=pigments(id);
   svg.style.fill=blue;
   svg.querySelectorAll('[fill="#ff6800"]').forEach(el=>el.style.fill=orange);
 }
 const sequence = (a,b,c) => [a,b,c,b,a];
 function dots(node,ids) {
   node.replaceChildren(...ids.map(i=>{const dot=document.createElement('span');dot.title=names[i];dot.style.backgroundColor=balls[i];return dot;}));
 }
 const lum=hex=>hex.slice(1).match(/../g).map(c=>parseInt(c,16)/255).reduce((s,c,i)=>s+[.2126,.7152,.0722][i]*(c<=.04045?c/12.92:((c+.055)/1.055)**2.4),0);
 const lightness = hex=>{const y=lum(hex);return Math.round(y>.008856?116*Math.cbrt(y)-16:903.3*y)};
 $('compare').onclick=()=>{
   const list=$('list');
   list.replaceChildren();
   for(const [title,rows] of Object.entries(groups)){
    const heading=document.createElement('h3');
    heading.textContent=title;
    list.append(heading);
    for(const [key,name,hex] of rows){
     const row=document.createElement('div');
     const shade=hex||$('custom').value;
     const dark=lum(shade)<.24;
     row.style.backgroundColor=shade;
     row.style.color=dark?'white':'#152035';
     const text=document.createElement('strong');
     text.textContent=name;
     row.append(text);
     for(const ink of [$('ink').value==='both'?'both':'stock',dark?'9010':'9005']){
       const button=document.createElement('button');
       const logo=$('mark').querySelector('svg').cloneNode(true);
       mark(logo,ink);
       logo.querySelectorAll('[id]').forEach(el=>el.removeAttribute('id'));
       button.title=name+' · '+Array.from($('ink').options).find(o=>o.value===ink).text;
       button.setAttribute('aria-label',button.title);
       button.onclick=()=>{
         $('coat').value=key;
         $('ink').value=ink;
         $('chart').close();
         update();
       };
       button.append(logo);
       row.append(button);
     }
     const stripe=$('dots').cloneNode(true);
     stripe.removeAttribute('id');
     stripe.className='sample';
     row.append(stripe);
     list.append(row);
    }
   }
   $('chart').showModal();
   $('chart').scrollTop=0;
 };
 balls.map((hex,i)=>[lightness(hex),hex,names[i]]).sort((a,b)=>a[0]-b[0]).forEach(([v,hex,name])=>{
   const row=document.createElement('div');
   row.innerHTML='<span style="background:'+hex+'"></span>'+name+'<b style="width:'+v+'%"></b>'+v;
   $('values').append(row);
 });
 const url = new URLSearchParams(location.search);
 const companion = new URL($('companion').href);
 function activate(on){
   document.body.classList.toggle('grey',on && $('mono').checked);
   document.body.classList.toggle('maple',on && $('table').checked);
 }
 function selection(count){
   const {coat,outer:a,inner:b,middle:c,ink,sheen}=Object.fromEntries(fields.map(id=>[id,$(id).value]));
   const ids=({1:[c],3:[b,c,b],4:[a,b,b,a],5:sequence(a,b,c)})[count];
   $('outer').parentElement.hidden=count<4;
   $('inner').parentElement.hidden=count===1;
   $('middle').parentElement.hidden=count===4;
   $('middle').labels[0].textContent=count===1?'Ball':'Centre';
   const [blue,orange]=pigments(ink);
   const [,,hex,satin,gloss]=paints.get(coat);
   const ground=hex||$('custom').value;
   $('customRow').hidden=coat!=='custom';
   $('strip').style.backgroundColor=ground;
   mark($('mark').querySelector('svg'),ink);
   dots($('dots'),ids);
   activate(true);
   const product=$('product');
   product.href=(sheen==='gloss'?gloss:satin)||mixing[sheen];
   product.textContent=satin?'View this finish at HORNBACH ↗':'Check the HORNBACH mixing service ↗';
   const q=new URLSearchParams(fields.map(id=>[id,$(id).value]));
   if(coat==='custom')q.set('tint',$('custom').value);
   for(const id of ['mono','table'])if($(id).checked)q.set(id,'1');
   companion.search=q;
   $('companion').href=companion.href;
   if($('mode'))q.set('layout',$('mode').value);
   if(location.protocol.startsWith('http') && location.hash==='#render'){
     const next='?'+q;
     if(location.search!==next)history.replaceState(null,'',next+'#render');
   }
   return {ground,blue,orange,sheen,colours:ids.map(i=>balls[i])};
 }
 fields.forEach(id=>{
   const val=url.get(id);
   const valid=Array.from($(id).options).some(o=>o.value===val);
   $(id).value=valid?val:defaults[id];
 });
 if(/^#[a-f0-9]{6}$/i.test(url.get('tint'))) $('custom').value=url.get('tint');
 $('custom').addEventListener('input',update);
 for(const id of ['mono','table']) $(id).checked=url.has(id);
 for(const id of [...fields,'mono','table'])$(id).addEventListener('change',update);
 return {activate, selection};
}
