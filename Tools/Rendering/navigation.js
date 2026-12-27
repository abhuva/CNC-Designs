// One gesture owns a pointer until release or cancellation. A project may
// claim a part drag at press time, or handle a tap after the pointer is up.
function bindNavigation(canvas, pan, {turn, begin, tap, hover, multi = false}) {
  const pointers = new Map();
  canvas.tabIndex = 0;
  const arrows = {
    ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1]
  };
  canvas.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === '+' || e.key === '-') {
      e.preventDefault();
      return turn(0, 0, e.key === '+' ? 1.15 : 1 / 1.15);
    }
    if (!Object.hasOwn(arrows, e.key)) return;
    e.preventDefault();
    const [x, y] = arrows[e.key];
    if (e.shiftKey) pan(-32 * x, -32 * y);
    else turn(.13 * x, .13 * y);
  });
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    turn(0, 0, Math.exp(-e.deltaY * .001));
  }, {passive: false});

  canvas.addEventListener('pointerdown', e => {
    if (e.button !== 0 || pointers.has(e.pointerId)) return;
    // Contour allows two independent grips, never two camera gestures.
    if (pointers.size && (!multi || e.shiftKey || [...pointers.values()].some(p => !p.move))) return;
    const action = e.shiftKey ? {pan: true} : begin?.(e, pointers);
    if (action === false || (pointers.size && !action?.move)) return;
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, {...action, x: e.clientX, y: e.clientY, moved: false});
  });
  canvas.addEventListener('pointermove', e => {
    const drag = pointers.get(e.pointerId);
    if (!drag) {
      if (!pointers.size && hover) canvas.style.cursor = !e.shiftKey && hover(e) ? 'pointer' : '';
      return;
    }
    if (drag.move) return drag.move(e);
    const dx = drag.x - e.clientX, dy = e.clientY - drag.y;
    if (!drag.pan && !drag.moved && (tap || drag.tap) && Math.hypot(dx, dy) < 5) return;
    drag.moved = true;
    canvas.style.cursor = 'grabbing';
    if (drag.pan) pan(dx, dy);
    else turn(dx * .009, dy * .009);
    drag.x = e.clientX;
    drag.y = e.clientY;
  });
  function release(id) {
    pointers.delete(id);
    if (canvas.hasPointerCapture(id)) canvas.releasePointerCapture(id);
    if (!pointers.size) canvas.style.cursor = '';
  }
  canvas.addEventListener('pointerup', e => {
    const drag = pointers.get(e.pointerId);
    if (!drag) return;
    release(e.pointerId);
    if (!drag.pan && !drag.move && !drag.moved && Math.hypot(drag.x-e.clientX, drag.y-e.clientY) < 5)
      (drag.tap ?? tap)?.(e);
  });
  for (const event of ['pointercancel', 'lostpointercapture'])
    canvas.addEventListener(event, e => release(e.pointerId));
  function cancel(partsOnly = false) {
    for (const [id, drag] of pointers) if (!partsOnly || drag.move) release(id);
  }
  return {pointers, cancel};
}
