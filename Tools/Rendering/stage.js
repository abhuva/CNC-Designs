// The stage owns the browser and Three.js lifecycle. A project supplies the model.
function mountViewer(data, options, createProject) {
  const T = THREE, $ = id => document.getElementById(id);
  const host = $('stage'), canvas = $('canvas');
  const fallback = $('fallback'), sidebar = document.querySelector('main > aside');
  const guide = $('guide'), reset = $('reset');
  const renderLink = document.querySelector('.pages #render');
  let renderer;
  try {
    renderer = new T.WebGLRenderer({
      canvas, alpha: true, antialias: true,
      preserveDrawingBuffer: !!options.preserveDrawingBuffer
    });
  } catch {
    if (renderLink) renderLink.hidden = true;
    canvas.hidden = reset.hidden = true;
    for (const child of host.children) if (child !== fallback) child.hidden = true;
    fallback.hidden = false;
    guide.textContent = 'Static preview · Enable WebGL for the interactive model';
    const heading = document.createElement('h2');
    heading.textContent = options.title;
    const notes = document.createElement('a');
    notes.href = 'Notes.html';
    notes.textContent = 'Design notes and files';
    sidebar.replaceChildren(heading);
    for (const [label, file] of Object.entries(options.previews ?? {})) {
      const link = document.createElement('a');
      link.href = file;
      link.textContent = label;
      const paragraph = document.createElement('p');
      paragraph.append(link);
      sidebar.append(paragraph);
      if (location.hash === '#' + label) fallback.src = file;
    }
    sidebar.append(notes);
    return null;
  }

  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(29, 1, 10, 12000);
  if (options.up !== 'y') camera.up.set(0, 0, 1);
  const orbit = {yaw: 0, pitch: 0, zoom: 1};
  const [minPitch, maxPitch] = options.pitch ?? [-1.5707, 1.5707];
  const [minZoom, maxZoom] = options.zoom ?? [.5, 6];
  const display = createDisplay(T, renderer, scene, camera, orbit, () => project.draw());
  const stage = {T, $, data, host, canvas, scene, camera, renderer, display, orbit};
  function size() {
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return false;
    const ratio = Math.min(2, devicePixelRatio);
    if (renderer.getPixelRatio() !== ratio) renderer.setPixelRatio(ratio);
    if (canvas.width !== Math.floor(w * ratio) || canvas.height !== Math.floor(h * ratio))
      renderer.setSize(w, h, false);
    return true;
  }
  size();
  const project = createProject(stage);
  function turn(dx, dy, scale = 1) {
    orbit.yaw += dx;
    orbit.pitch = T.MathUtils.clamp(orbit.pitch + dy, minPitch, maxPitch);
    orbit.zoom = T.MathUtils.clamp(orbit.zoom * scale, minZoom, maxZoom);
    project.draw();
  }
  const navigation = display.navigate({...project.actions, turn});
  reset.onclick = () => {
    navigation.cancel();
    display.resetPan();
    project.reset();
  };
  project.start(navigation);
  if (renderLink) {
    // Both views share this stage. Fragment links also work from Notes and offline.
    const inspectLink = document.querySelector('.pages a[href="Review.html"]');
    inspectLink.href = '#inspect';
    renderLink.href = '#render';
    const title = document.title;
    function selectView() {
      const render = location.hash === '#render';
      const view = render ? 'render' : 'inspect';
      navigation.cancel();
      for (const element of document.querySelectorAll('[data-only]'))
        element.hidden = element.dataset.only !== view;
      (render ? inspectLink : renderLink).removeAttribute('aria-current');
      (render ? renderLink : inspectLink).setAttribute('aria-current','page');
      document.title = render ? title.replace(/Inspect$/, 'Render') : title;
      project.setView(view);
    }
    window.addEventListener('hashchange', selectView);
    selectView();
  }
  new ResizeObserver(() => {
    if (size()) (project.resize ?? project.draw)();
  }).observe(host);
  return {...stage, navigation, project};
}
