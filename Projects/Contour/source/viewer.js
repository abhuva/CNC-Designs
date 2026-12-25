const $ = (id) => document.getElementById(id),
  T = THREE;
const clamp = (t, a, b) => Math.max(a, Math.min(t, b));
let enclosure = "closed",
  lanes = [],
  az,
  el,
  zoom,
  frame,
  prev;
const scene = new T.Scene(),
  camera = new T.OrthographicCamera(-1, 1, 1, -1, 1, 9000),
  canvas = $("canvas"),
  renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
camera.up.set(0, 0, 1);
const key = new T.DirectionalLight(0xfff3de, 1.65);
key.position.set(-260, -410, 790);
const fill = new T.DirectionalLight(0xe5f2ff, 0.62);
fill.position.set(200, 450, 300);
scene.add(key, fill, new T.HemisphereLight(0xfff9f0, 0xe1dfd3, 1.22));
const plane = new T.Mesh(
  new T.PlaneGeometry(3000, 3000),
  new T.ShadowMaterial({ opacity: 0.18 }),
);
plane.receiveShadow = true;
plane.position.z = -0.12;
scene.add(plane);
const display = createDisplay(T, renderer, scene, camera, aim);
const target = new T.Vector3();
let extent;
const mats = {},
  geo = {};
for (let [id, col] of Object.entries(data.colors))
  mats[id] = new T.MeshStandardMaterial({
    color: col,
    roughness: 0.72,
    metalness: ["brass", "steel"].includes(id) ? 0.35 : 0,
    flatShading: true,
  });

function mesh(q, k) {
  const name = q.name + k;
  if (!geo[name]) {
    const [pts, f] = q.meshes[k],
      g = (geo[name] = new T.BufferGeometry());
    g.setAttribute("position", new T.Float32BufferAttribute(pts.flat(), 3));
    g.setIndex(f.flat());
    g.computeVertexNormals();
  }
  return geo[name];
}
function node(parent) {
  let n = new T.Group();
  parent.add(n);
  return n;
}
function lane(name, i) {
  let q = data[name],
    root = node(scene),
    truck = node(root),
    head = node(truck),
    wheel = node(head),
    grip = node(head),
    lid = node(root),
    frontFix = node(root),
    rearFix = node(root);
  const groups = {
    base: root,
    truck,
    head,
    wheel,
    grip,
    lid,
    frontFix,
    rearFix,
  };
  const l = {
    q,
    i,
    root,
    truck,
    head,
    wheel,
    grip,
    lid,
    frontFix,
    rearFix,
    idx: q.demo[0],
    x: q.demo[1],
    playing: false,
    dir: 1,
    flip: false,
  };
  wheel.position.z = 80;
  for (let [k, c, g] of q.parts) {
    let o = new T.Mesh(
      mesh(q, k),
      mats[c === "accent" ? (i ? "red" : "teal") : c],
    );
    groups[g].add(o);
    o.castShadow = o.receiveShadow = true;
    o.userData.grip = g === "grip";
    o.userData.move = ["head", "truck", "wheel", "grip"].includes(g);
    if (g === "wheel") o.position.z = -80;
  }
  l.panel = new T.Mesh(mesh(q, q.names[l.idx]), mats.light);
  l.panel.castShadow = l.panel.receiveShadow = true;
  root.add(l.panel);
  l.face = l.panel.clone();
  root.add(l.face);
  let row = document.createElement("div");
  row.className = "lane";
  let options = q.paths
    .map(
      ([h, n], j) =>
        '<option value="' +
        j +
        '">' +
        (n
          ? n + (n === 1 ? " hill" : " waves") + " · " + h + " mm"
          : h
            ? "Rise · " + h + " mm"
            : "Level") +
        "</option>",
    )
    .join("");
  let title = q.name + " · " + q.deck + " mm";
  row.innerHTML =
    '<div class="row"><label for="path' +
    i +
    '" class="side">' +
    title +
    '</label><output id="lift' +
    i +
    '" class="metric"></output></div><div class="choices"><select id="path' +
    i +
    '" aria-label="Insert ' +
    (i + 1) +
    '">' +
    options +
    '</select><button id="flip' +
    i +
    '">Flip</button><button class="go" id="go' +
    i +
    '">Play</button></div>' +
    '<input id="pos' +
    i +
    '" type="range" min="0" max="' +
    q.travel +
    '" step=".25" aria-label="Hand ' +
    (i + 1) +
    ' travel in millimetres"><div class="travel" id="travel' +
    i +
    '"></div><div class="heights" id="heights' +
    i +
    '"></div>';
  $("lanes").append(row);
  $("path" + i).onchange = (e) => {
    l.playing = false;
    l.idx = +e.target.value;
    refresh(l);
    draw();
  };
  $("flip" + i).onclick = () => {
    l.flip = !l.flip;
    l.playing = false;
    refresh(l);
    draw();
  };
  $("pos" + i).oninput = (e) => {
    l.playing = false;
    l.x = +e.target.value;
    position(l);
    draw();
  };
  $("go" + i).onclick = () => {
    l.playing = !l.playing;
    if (l.x === q.travel) l.dir = -1;
    if (l.x === 0) l.dir = 1;
    position(l);
    if (l.playing && !frame) {
      prev = undefined;
      frame = requestAnimationFrame(tick);
    }
  };
  refresh(l);
  return l;
}
function height(l) {
  const L = l.q.travel,
    a = l.q.heights[l.idx],
    u = clamp(4 * (l.flip ? L - l.x : l.x), 0, 4 * L),
    j = Math.min(Math.floor(u), 4 * L - 1);
  return a[j] + (a[j + 1] - a[j]) * (u - j);
}
function surface(l) {
  return l.q.rise + 205 + height(l);
}
function casing(l) {
  const exploded = enclosure === "explode",
    open = enclosure === "open";
  const spread = exploded ? 140 : 0;
  l.face.position.y = -138 - spread;
  l.panel.position.y = spread;
  l.frontFix.position.y = -1.38 * spread;
  l.rearFix.position.y = 1.38 * spread;
  l.grip.position.y = -1.85 * spread;
  l.face.visible = l.frontFix.visible = !open;
  l.lid.visible = !open && !exploded;
}
function show(k) {
  enclosure = k;
  for (let id of ["closed", "open", "explode"])
    $(id).setAttribute("aria-pressed", k === id);
  for (let l of lanes) casing(l);
  if (k === "explode" && $("orientation").value !== "across")
    $("orientation").value = "across";
  pose(k === "explode" ? "detail" : "whole");
}
function position(l) {
  let i = l.i,
    h = height(l),
    L = l.q.travel;
  l.truck.position.x = l.x - L / 2;
  l.head.position.z = h;
  l.wheel.rotation.y = l.x / 10;
  $("go" + i).textContent = l.playing ? "Pause" : "Play";
  $("pos" + i).value = l.x;
  $("pos" + i).setAttribute(
    "aria-valuetext",
    Math.round(l.x) + " mm of " + L + ", lift " + h.toFixed(1) + " mm",
  );
  $("travel" + i).textContent = Math.round(l.x) + " / " + L + " mm travel";
  $("lift" + i).textContent = h.toFixed(1) + " mm lift";
  $("heights" + i).textContent =
    "Grip centre " +
    Math.round(164 + h) +
    " mm · Palm " +
    Math.round(surface(l)) +
    " mm";
}
function refresh(l) {
  let i = l.i;
  $("path" + i).value = l.idx;
  $("flip" + i).disabled = l.q.paths[l.idx][1] !== 0 || l.idx === 0;
  if ($("flip" + i).disabled) l.flip = false;
  $("flip" + i).setAttribute("aria-pressed", l.flip);
  l.panel.geometry = mesh(l.q, l.q.names[l.idx]);
  l.face.geometry = l.panel.geometry;
  // Panels are in assembly coordinates. Mirror travel while preserving height.
  l.panel.scale.x = l.face.scale.x = l.flip ? -1 : 1;
  position(l);
}
function draw() {
  plane.visible = renderer.shadowMap.enabled;
  display.render(target, extent);
}
function tick(time) {
  frame = 0;
  let dt = prev == null ? 0 : Math.min(100, time - prev);
  prev = time;
  for (let l of lanes)
    if (l.playing) {
      l.x = clamp(l.x + (l.dir * dt * l.q.travel) / 5750, 0, l.q.travel);
      if (l.x >= l.q.travel) l.dir = -1;
      if (l.x === 0 && l.dir === -1) {
        l.playing = false;
        l.dir = 1;
      }
      position(l);
    }
  draw();
  if (lanes.some((l) => l.playing)) frame = requestAnimationFrame(tick);
}
const layouts = {
  sizes: ["Compact", "Large"],
  compact: ["Compact"],
  large: ["Large"],
  smallPair: ["Compact", "Compact"],
  largePair: ["Large", "Large"],
};
function cancelDrags(partsOnly = false) {
  for (const [id, drag] of pointers) {
    if (partsOnly && !drag.l) continue;
    pointers.delete(id);
    if (canvas.hasPointerCapture(id)) canvas.releasePointerCapture(id);
  }
}
function arrange() {
  cancelDrags();
  cancelAnimationFrame(frame);
  frame = 0;
  for (let l of lanes) scene.remove(l.root);
  $("lanes").replaceChildren();
  lanes = layouts[$("setup").value].map(lane);
  if (lanes.length === 1 && $("orientation").value === "mixed")
    $("orientation").value = "across";
  show(enclosure);
}
$("setup").onchange = arrange;
function presets(ratio) {
  if (!["smallPair", "largePair"].includes($("setup").value)) {
    $("setup").value = $("setup").value === "large" ? "largePair" : "smallPair";
    arrange();
  }
  for (let l of lanes) {
    l.idx = ratio ? 6 - l.i : 3;
    l.x = 0;
    l.flip = !ratio && l.i === 1;
    l.playing = false;
    l.dir = 1;
    refresh(l);
  }
  pose($("orientation").value === "across" ? "whole" : "top");
}
$("opposite").onclick = () => presets(false);
$("ratio").onclick = () => presets(true);
const poses = { whole: [0.26, 0.39], detail: [0.92, 0.62], top: [0, 1.565] };
for (let k of ["closed", "open", "explode"]) $(k).onclick = () => show(k);
function layout() {
  let orientation = $("orientation").value;
  let centers = [],
    widths = [];
  for (let l of lanes) {
    const turned =
      orientation === "reach" || (orientation === "mixed" && l.i === 1);
    l.root.rotation.z = turned ? ((l.i ? -1 : 1) * Math.PI) / 2 : 0;
    let half = enclosure === "explode" ? 370 : l.q.depth / 2;
    let midpoint = enclosure === "explode" ? -128 : l.q.front + l.q.depth / 2;
    centers.push(turned ? midpoint * Math.sign(l.root.rotation.z) : 0);
    widths.push(turned ? half : l.q.deck / 2);
  }
  for (let l of lanes) {
    l.root.position.x =
      centers[l.i] +
      (lanes.length === 1
        ? 0
        : (l.i ? 1 : -1) *
          (widths[1 - l.i] + (orientation === "reach" ? 76 : 20)));
    l.root.position.y =
      l.root.rotation.z === 0 ? 0 : orientation === "mixed" ? -135 : 0;
  }
}
$("orientation").onchange = () => {
  if (enclosure === "explode") enclosure = "closed";
  if (lanes.length === 1 && $("orientation").value === "mixed") {
    $("setup").value =
      lanes[0].q.name === "Compact" ? "smallPair" : "largePair";
    arrange();
  }
  for (let k of ["closed", "open", "explode"])
    $(k).setAttribute("aria-pressed", enclosure === k);
  for (let l of lanes) casing(l);
  pose($("orientation").value === "across" ? "whole" : "top");
};
function pose(k) {
  [az, el] = poses[k];
  zoom = 1;
  layout();
  $("tip").textContent =
    enclosure === "explode"
      ? "Parts separated for inspection · Lid omitted"
      : "Drag a grip or pad · Orbit the background · Scroll to zoom";
  aim();
}
function aim() {
  // Part drags use the screen scale at pointer-down. Preserve background orbit.
  cancelDrags(true);
  const w = canvas.clientWidth,
    h = canvas.clientHeight;
  if (!w || !h || !lanes.length) return;
  const aspect = w / h;
  let D = new T.Vector3(
    Math.sin(az) * Math.cos(el),
    -Math.cos(az) * Math.cos(el),
    Math.sin(el),
  );
  let U = new T.Vector3(Math.cos(az), Math.sin(az), 0),
    V = D.clone().cross(U);
  let r = 0,
    points = [];
  for (let l of lanes)
    for (let s of [-1, 1]) {
      const h = l.q.rise,
        b = l.q.deck / 2,
        W = l.q.width / 2,
        f = enclosure === "explode" ? 140 : 0;
      for (let [y, z, x] of [
        [l.q.front, 0, b],
        [l.q.front + l.q.depth, 0, b],
        [-106 - 1.38 * f, h + 155, W],
        [68 + 1.38 * f, h + 155, W],
        [-106 - 1.38 * f, 0, W],
        [68 + 1.38 * f, 0, W],
        [-133, 2 * h + 205, W + 19],
        [57, 2 * h + 205, W + 19],
        [-230 - 1.85 * f, h + 231, W - 37],
        [-230 - 1.85 * f, 63, W - 37],
      ]) {
        points.push(
          new T.Vector3(s * x, y, z)
            .applyAxisAngle(new T.Vector3(0, 0, 1), l.root.rotation.z)
            .add(l.root.position),
        );
      }
    }
  const bounds = new T.Box3().setFromPoints(points);
  bounds.getCenter(target);
  extent = bounds.getSize(new T.Vector3()).length();
  // Fit the complete stroke with either projection, including the near edge.
  const distance = 1.52 * extent;
  for (let p of points) {
    let vec = p.sub(target);
    let scale = display.camera.isPerspectiveCamera
      ? distance / (distance - vec.dot(D)) / 1.1
      : 1;
    r = Math.max(
      r,
      scale *
        Math.max(
          Math.abs(vec.dot(U)) / (aspect * 0.93),
          Math.abs(vec.dot(V)) / (w < 700 ? 0.7 : 0.86),
        ),
    );
  }
  camera.top = r / zoom;
  camera.bottom = -camera.top;
  camera.right = camera.top * aspect;
  camera.left = -camera.right;
  camera.updateProjectionMatrix();
  camera.position.copy(target).addScaledVector(D, distance);
  camera.lookAt(target);
  draw();
}
function resize() {
  renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
  aim();
}
new ResizeObserver(resize).observe($("view"));
const ray = new T.Raycaster(),
  pointers = new Map();
function proj(l, t, grip = false) {
  let p = new T.Vector3(
    t - l.q.travel / 2,
    grip ? -208 + l.grip.position.y : -38,
    grip ? 164 + height(l) : surface(l),
  )
    .applyAxisAngle(new T.Vector3(0, 0, 1), l.root.rotation.z)
    .add(l.root.position)
    .project(display.camera);
  return new T.Vector2(
    p.x * canvas.clientWidth * 0.5,
    -p.y * canvas.clientHeight * 0.5,
  );
}
function shown(o) {
  for (let p = o; p; p = p.parent) if (!p.visible) return false;
  return true;
}
canvas.onpointerdown = (e) => {
  const rect = canvas.getBoundingClientRect();
  ray.setFromCamera(
    new T.Vector2(
      ((e.clientX - rect.left) * 2) / rect.width - 1,
      1 - ((e.clientY - rect.top) * 2) / rect.height,
    ),
    display.camera,
  );
  const o = ray
    .intersectObjects(
      lanes.map((l) => l.root),
      true,
    )
    .find((f) => shown(f.object))?.object;
  let drag = { x: e.clientX, y: e.clientY, a: az, b: el };
  if (o?.userData.move) {
    let group = o;
    while (group.parent !== scene) group = group.parent;
    let l = lanes.find((l) => l.root === group),
      g = o.userData.grip,
      d = proj(l, l.x + 5, g)
        .sub(proj(l, l.x - 5, g))
        .multiplyScalar(0.1);
    if ([...pointers.values()].some((p) => p.l === l)) return;
    if (d.length() > 0.08) {
      drag.l = l;
      drag.d = d;
      drag.t = l.x;
      l.playing = false;
      position(l);
    }
  }
  if (pointers.size && !drag.l) return;
  pointers.set(e.pointerId, drag);
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove = (e) => {
  const drag = pointers.get(e.pointerId);
  if (!drag) return;
  const dx = e.clientX - drag.x,
    dy = e.clientY - drag.y;
  if (drag.l) {
    let { l, t, d } = drag;
    l.x = clamp(t + (dx * d.x + dy * d.y) / d.lengthSq(), 0, l.q.travel);
    position(l);
    draw();
    return;
  }
  az = drag.a - dx * 0.008;
  el = clamp(drag.b + dy * 0.007, 0.005, 1.565);
  aim();
};
canvas.onpointerup =
  canvas.onpointercancel =
  canvas.onlostpointercapture =
    (e) => pointers.delete(e.pointerId);
canvas.addEventListener(
  "wheel",
  (e) => {
    e.preventDefault();
    zoom = clamp(zoom * Math.exp(-e.deltaY * 0.0012), 0.55, 3.8);
    aim();
  },
  { passive: false },
);
arrange();
resize();
