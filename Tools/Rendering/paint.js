// Matte varnishes shared by the magnetic boards.
function createPaint(select, update, initial = '9001') {
  const paints = new Map([
    ['9001', ['Cream white', '#fffae6']],
    ['red', ['Pastel red', '#e7a19a']],
    ['green', ['Pastel green', '#b2cdb5']],
    ['blue', ['Pastel blue', '#aacbe2']],
    ['yellow', ['Pastel yellow', '#f3df9e']]
  ]);
  for (const [key, [name]] of paints) select.add(new Option(name, key));
  if (paints.has(initial)) select.value = initial;
  select.onchange = update;
  return () => paints.get(select.value)[1];
}
