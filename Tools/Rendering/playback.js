// Own the menu, keyboard interaction and icon state. The model owns timing.
function createPlayback($, update, toggle, action) {
  const show = $('show'), panel = $('layer-panel'), play = $('play');
  const groups = new Map();
  for (const input of $('visibility').querySelectorAll('input[data-part]')) {
    groups.set(input.dataset.part, input);
    input.onchange = update;
  }
  function expand(open) {
    if (!panel) return;
    if (open) {
      const room = innerHeight - show.getBoundingClientRect().bottom - 18;
      panel.style.setProperty('--menu-height', Math.max(100,room) + 'px');
    }
    panel.hidden = !open;
    show.setAttribute('aria-expanded', String(open));
  }
  if (panel) {
    show.onclick = () => expand(panel.hidden);
    const visibility = $('visibility');
    function dismiss(event) {
      if (!panel.hidden && !visibility.contains(event.target)) expand(false);
    }
    document.addEventListener('pointerdown', dismiss);
    document.addEventListener('focusin', dismiss);
    visibility.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !panel.hidden) {
        expand(false);
        show.focus();
      }
    });
  } else {
    // The original two-sheet drawings have only a ball toggle.
    show.onclick = () => {
      show.setAttribute('aria-pressed', String(!visible('ball')));
      update();
    };
  }
  function visible(key) {
    if (!panel) return key !== 'ball' || show.getAttribute('aria-pressed') === 'true';
    return groups.get(key)?.checked !== false;
  }
  function playing(on, name = action) {
    play.title = (on ? 'Stop ' : 'Play ') + name;
    play.setAttribute('aria-label', play.title);
    play.querySelector('path').style.display = on ? 'none' : '';
    play.querySelector('rect').style.display = on ? '' : 'none';
  }
  function reset() {
    expand(false);
    if (!panel) show.setAttribute('aria-pressed', 'true');
    for (const input of groups.values()) input.checked = true;
  }
  function enable(enabled) {
    play.hidden = !enabled;
    if (!panel) show.title = enabled ? 'Hide balls' : 'Show balls';
  }
  play.onclick = toggle;
  playing(false);
  return {visible, playing, reset, enable, close: () => expand(false)};
}

// Test visible parts against the same camera that drew them, including after a pan.
function createPartPicker(T, canvas, camera, parts) {
  const ray = new T.Raycaster(), pointer = new T.Vector2();
  return event => {
    const rect = canvas.getBoundingClientRect();
    pointer.set(2 * (event.clientX - rect.left) / rect.width - 1,
                1 - 2 * (event.clientY - rect.top) / rect.height);
    ray.setFromCamera(pointer,camera);
    return ray.intersectObjects(parts().filter(mesh => mesh.visible),false)[0]?.object;
  };
}
