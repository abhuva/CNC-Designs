(() => {
  const byId=id=>document.getElementById(id);
  const piece=byId('piece'), players=byId('players');
  const games=[...document.querySelectorAll('[data-needs]')];
  function filter(){
    const query=new URLSearchParams();
    for(const input of [piece,players])if(input.value)query.set(input.id,input.value);
    for(const g of games){
      const needs=g.dataset.needs.split(' ');
      const fits=needs.includes(piece.value)||(piece.value==='board'&&needs.every(k=>k==='track'));
      g.hidden=!!((players.value&&g.dataset.players!==players.value)||(piece.value&&!fits));
    }
    byId('noGames').hidden=games.some(g=>!g.hidden);
    const target=byId(location.hash.slice(1));
    const suffix=(query.size?'?'+query:'')+(target?.hidden?'':location.hash);
    history.replaceState(null,'',location.pathname+suffix);
    byId('language').href=byId('language').pathname+suffix;
  }
  const params=new URLSearchParams(location.search);
  for(const input of [piece,players]){
    input.value=params.get(input.id)||'';
    if(!input.value)input.value='';
    input.onchange=filter;
  }
  byId('clear').onclick=()=>{piece.value=players.value='';filter()};
  byId('gameFilters').hidden=false;
  window.addEventListener('hashchange',filter);
  filter();
})();
