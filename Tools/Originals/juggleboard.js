function createProject({T, $, data, canvas, scene, camera, renderer, display, orbit}) {
  const colors = {Maple:0xe9bd87,Honey:0xb77743,Walnut:0x804729,Steel:0x8cabbc,Red:0xd63927,Green:0x1b8c5a,Blue:0x2678b6,Teal:0x087b7c,Gold:0xf9ac27};
  const geometries = {}, materials = {};
  function buffer(encoded, Type) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    return new Type(bytes.buffer);
  }
  function makePart([key,color,mat,shift,role]) {
    const ball = role === 'ball';
    const engraved = key === 'Top' || key === 'lane1' || key === 'Bottom';
    if (!geometries[key]) {
      const [verts, faces] = data.meshes[key];
      const geo = geometries[key] = new T.BufferGeometry();
      geo.setAttribute('position', new T.BufferAttribute(buffer(verts,Float32Array),3));
      geo.setIndex(new T.BufferAttribute(buffer(faces,Uint16Array),1));
      if (engraved) {
        // The top is recessed from Z=12. Underside lettering cuts up from Z=0.
        const points = geo.getAttribute('position');
        const tint = new T.BufferAttribute(new Float32Array(points.count * 3).fill(1), 3);
        for (let i = 0; i < points.count; i++) {
          if (key === 'Bottom' && points.getZ(i) === 2) tint.setXYZ(i, .34, .22, .14);
          else if (points.getZ(i) === 9) tint.setXYZ(i, .56, .34, .2);
        }
        geo.setAttribute('color', tint);
      }
      if (ball) geo.computeVertexNormals();
      geo.computeBoundingBox();
    }
    // The middle and bottom sheets share a wood colour, but only the engraved sheet supplies vertex colours.
    const materialKey = `${role}:${color}:${engraved}`;
    const material = materials[materialKey] ??= new T.MeshPhongMaterial({
      color:colors[color], shininess:ball?52:14, specular:ball || role==='magnet' ? 0x888888 : 0x111111,
      vertexColors:engraved, flatShading:!ball, side:T.DoubleSide, shadowSide:T.BackSide,
      polygonOffset:role==='wood', polygonOffsetUnits:4
    });
    const mesh = new T.Mesh(geometries[key], material);
    mesh.userData.role = role;
    if (role === 'wood') display.outline(mesh);
    mesh.applyMatrix4(new T.Matrix4().set(...mat.flat()));
    if (ball) {
      const mark = new T.Line(ring, line);
      mark.rotation.x = .55;
      mesh.add(mark);
    }
    return {mesh, key, ball, origin:mesh.position.clone(), shift:new T.Vector3(...shift)};
  }

  const target = new T.Vector3(), bounds = new T.Box3();
  const mode = $('mode');
  const gap = $('amount'), show = $('show'), panel = $('layer-panel'), play = $('play');
  const groups = new Map();
  for (const input of document.querySelectorAll('input[data-part]')) {
    groups.set(input.dataset.part, input);
    input.onchange = update;
  }
  function expand(open) {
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
      show.setAttribute('aria-pressed', String(!visible));
      update();
    };
  }
  let finish, picker, finished = false, visible = true;
  let parts, lanes, meshes = [], direction;
  const pocket = 400, radius = 40, beat = 500;
  const {start, rise: heights, rollingRadius, radians} = data.roll;
  // Compare straight runs at the same spin rate as a 60 mm opening.
  // The animation is paced, not a prediction of the time after a push.
  const rollTime = rollingRadius ? 1650 * Math.sqrt(radius**2 - 30**2) / rollingRadius : 1650;
  let navigation, frame, nextBeat, nextLane;

  // A faint mould line makes the rotation of a single-colour ball visible.
  const circle = new T.EllipseCurve(0, 0, radius, radius);
  const ring = new T.BufferGeometry().setFromPoints(circle.getPoints(96));
  const line = new T.LineBasicMaterial({color:0x301916, transparent:true, opacity:.23, depthWrite:false});
  // Both ends match. The builder measures the rise from the pocket using
  // this board's two actual profiles, including the lip of each opening.
  const peak = Math.max(...heights);
  function sample(values, x) {
    const t = T.MathUtils.clamp((Math.abs(x) - start) / (pocket - start), 0, 1);
    const index = t * (values.length - 1);
    const i = Math.floor(index);
    return T.MathUtils.lerp(values[i], values[Math.ceil(index)], index - i);
  }
  function place(lane) {
    const {mesh, origin, shift, position, centre} = lane;
    mesh.position.copy(origin).addScaledVector(shift, finished ? 0 : gap.valueAsNumber / 100);
    mesh.position.x = centre + position;
    mesh.position.z += sample(heights, position);
    mesh.rotation.y = radians
      ? Math.sign(position) * (Math.min(Math.abs(position), start) / rollingRadius + sample(radians, position))
      : position / radius;
  }

  function pattern(on) {
    nextBeat = on ? performance.now() : null;
    nextLane = 0;
    play.title = on ? 'Stop pattern' : 'Play pattern';
    play.setAttribute('aria-label', play.title);
    play.querySelector('path').style.display = on ? 'none' : '';
    play.querySelector('rect').style.display = on ? '' : 'none';
    if (on && !frame) frame = requestAnimationFrame(animate);
  }
  function roll(lane, now) {
    if (!visible || lane.start != null) return;
    lane.start = now;
    lane.from = lane.position;
    if (!frame) frame = requestAnimationFrame(animate);
  }
  function animate(now) {
    if (nextBeat != null && now >= nextBeat && lanes[nextLane].start == null) {
      roll(lanes[nextLane], now);
      nextLane = (nextLane + 1) % lanes.length;
      // On short boards leave time for the first ball to settle before it returns.
      const rest = rollTime + 450 - (lanes.length - 1) * beat;
      nextBeat = now + (nextLane === 0 ? Math.max(beat, rest) : beat);
    }
    let moving = false;
    for (const lane of lanes) {
      if (lane.start == null) continue;
      // Short push out of the pocket, steady roll, then slow into the catch.
      const t = T.MathUtils.clamp((now - lane.start) / rollTime, 0, 1);
      const ramp = .18;
      const ease = u => u * u / (2 * ramp * (1 - ramp));
      const progress = t < ramp ? ease(t) : t > 1 - ramp ? 1 - ease(1 - t) : (t - ramp / 2) / (1 - ramp);
      lane.position = lane.from * (1 - 2 * progress);
      place(lane);
      if (t === 1) lane.start = null;
      else moving = true;
    }
    renderer.render(scene, camera);
    frame = moving || nextBeat != null ? requestAnimationFrame(animate) : null;
  }

  function draw() {
    finish?.setShadows(renderer.shadowMap.enabled);
    display.renderBounds(bounds, target, Math.max(1300, bounds.max.x - bounds.min.x));
  }
  function update() {
    visible = finished || (panel ? groups.get('ball').checked : show.getAttribute('aria-pressed') === 'true');
    if (!panel) show.title = visible ? 'Hide balls' : 'Show balls';
    play.hidden = !visible;
    if (!visible) pattern(false);
    const t = finished ? 0 : gap.valueAsNumber/100;
    $('gap').textContent = gap.hasAttribute('data-connectors') ? gap.value+'%' : Number((40*t).toFixed(1))+' mm';
    gap.setAttribute('aria-valuetext',$('gap').textContent);
    bounds.makeEmpty();
    for (const part of parts) {
      const {mesh,ball,origin,shift,key} = part;
      if (finished && !part.setFinish && mesh.userData.role !== 'magnet')
        part.setFinish = finish.prepare(mesh, key);
      part.setFinish?.(finished);
      const group = groups.get(mesh.userData.role === 'wood' ? key : mesh.userData.role);
      mesh.visible = finished || (ball ? visible : group?.checked !== false);
      mesh.position.copy(origin).addScaledVector(shift,t);
      // Frame the full range of motion once, independent of ball rotation.
      if (ball) mesh.position.z += peak;
      bounds.union(mesh.geometry.boundingBox.clone().translate(mesh.position));
    }
    lanes.forEach(place);
    if (finished) finish.configure(lanes, picker.selection(lanes.length));
    bounds.getCenter(target);
    draw();
  }
  function reset() {
    pattern(false);
    cancelAnimationFrame(frame);
    frame = null;
    navigation.cancel();
    display.resetPan();
    if (!finished) {
      gap.value = 0;
      if (panel) expand(false);
      else show.setAttribute('aria-pressed', 'true');
      for (const input of groups.values()) input.checked = true;
    }
    for (const lane of lanes) {
      lane.start = null;
      lane.position = lane.origin.x - lane.centre;
    }
    const [x,y,z] = direction;
    orbit.yaw = Math.atan2(x,-y);
    orbit.pitch = Math.atan2(z,Math.hypot(x,y));
    orbit.zoom = 1;
    update();
  }
  const assemblies = {};
  function choose(key) {
    if (meshes.length) scene.remove(...meshes);
    parts = assemblies[key] ??= data.models[key].map(makePart);
    meshes = parts.map(part => part.mesh);
    scene.add(...meshes);
    lanes = parts.filter(part => part.ball);
    // Measure travel from each track's midpoint, including rows shifted lengthwise.
    lanes.forEach((lane, i) => { lane.centre = data.roll.centres?.[key]?.[i] ?? 0; });
    direction = data.views[key].direction;
    if (mode) $('note').textContent = data.views[key].note;
    $('pattern').textContent = lanes.length === 1
      ? 'Play rolls the ball back and forth. With the track in focus, press 1 for a single roll.'
      : 'Play starts with the red ball and sends the others off one after another. You can also press 1–'+lanes.length+' with the board in focus.';
    reset();
  }
  if (mode) {
    for (const [key,view] of Object.entries(data.views)) mode.add(new Option(view.title, key));
    mode.onchange = () => choose(mode.value);
  }
  function setView(view) {
    finished = view === 'render';
    if (finished) {
      finish ??= createFinish(T, data.finish, draw);
      picker ??= createPicker($, update);
    }
    expand(false);
    update();
  }

  play.onclick = () => pattern(nextBeat == null);
  gap.oninput = update;
  const ray = new T.Raycaster(), pointer = new T.Vector2();
  function pick(e) {
    if (!visible) return;
    const rect = canvas.getBoundingClientRect();
    pointer.set(2 * (e.clientX - rect.left) / rect.width - 1, 1 - 2 * (e.clientY - rect.top) / rect.height);
    ray.setFromCamera(pointer,camera);
    const hit = ray.intersectObjects(meshes.filter(mesh => mesh.visible), false)[0];
    return lanes.find(lane => lane.mesh === hit?.object);
  }
  const actions = {
    hover: pick,
    begin(e) {
      const lane = pick(e);
      if (lane) return {tap: () => roll(lane, performance.now())};
    }
  };
  canvas.onkeydown = e => {
    if (/^[1-5]$/.test(e.key) && +e.key <= lanes.length && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey)
      roll(lanes[Number(e.key) - 1], performance.now());
  };

  return {draw, reset, actions, setView,
    start(input) {
      navigation = input;
      const layout = new URLSearchParams(location.search).get('layout');
      if (mode && Object.hasOwn(data.models, layout)) mode.value = layout;
      choose(mode ? mode.value : 'compact');
    }
  };
}
