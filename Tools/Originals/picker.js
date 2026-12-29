// Approximate screen colours. Ball sets run from the outer lane to the centre.
function createPicker($, update) {
  const paints = new Map([
    ['9001', ['Cream white', '#fffae6']],
    ['red', ['Pastel red', '#e7a19a']],
    ['green', ['Pastel green', '#b2cdb5']],
    ['blue', ['Pastel blue', '#aacbe2']],
    ['yellow', ['Pastel yellow', '#f3df9e']]
  ]);
  const ball = {Pink:'#f44a66', Blue:'#1c68ba', Green:'#01b949', White:'#e5e5e5',
    Teal:'#019b83', Orange:'#f27327', Yellow:'#dede2e', Red:'#c32929'};
  const sets = new Map([
    ['pink-blue-green', ['Pink','Blue','Green']],
    ['yellow-red-white', ['Yellow','Red','White']],
    ['white-teal-orange', ['White','Teal','Orange']],
    ['orange-blue-yellow', ['Orange','Blue','Yellow']]
  ]);
  const query = new URLSearchParams(location.search);
  const companion = new URL($('companion').href);
  const coat = $('coat'), set = $('ball-set'), strip = $('strip');
  for (const [key, [name]] of paints) coat.add(new Option(name, key));
  for (const [key, names] of sets) set.add(new Option(names.join(' · '), key));
  if (paints.has(query.get('coat'))) coat.value = query.get('coat');
  if (sets.has(query.get('balls'))) set.value = query.get('balls');
  coat.onchange = set.onchange = update;

  function selection(count) {
    const ground = paints.get(coat.value)[1];
    const [a,b,c] = sets.get(set.value);
    const names = {1:[c], 3:[b,c,b], 4:[a,b,b,a], 5:[a,b,c,b,a]}[count];
    const colours = names.map(name => ball[name]);
    strip.style.backgroundColor = ground;
    strip.replaceChildren(...names.map(name => {
      const dot = document.createElement('span');
      dot.style.backgroundColor = ball[name];
      dot.title = name;
      return dot;
    }));
    const q = new URLSearchParams({coat:coat.value, balls:set.value});
    companion.search = q;
    $('companion').href = companion.href;
    if ($('mode')) q.set('layout', $('mode').value);
    if (location.protocol.startsWith('http') && location.hash === '#render' && location.search !== '?' + q)
      history.replaceState(null, '', '?' + q + '#render');
    return {ground, colours};
  }
  return {selection};
}
