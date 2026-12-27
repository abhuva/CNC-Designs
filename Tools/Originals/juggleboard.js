function createProject({T, $, data, canvas, scene, camera, renderer, display, orbit}) {
  const colors = {Maple:0xe9bd87,Honey:0xb77743,Walnut:0x804729,Red:0xd63927,Green:0x1b8c5a,Blue:0x2678b6,Teal:0x087b7c,Gold:0xf9ac27};
  const geometries = {}, materials = {};
  function buffer(encoded, Type) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    return new Type(bytes.buffer);
  }
  function makePart([key,color,mat,shift,role]) {
    const ball = role === 'ball';
    const engraved = key === 'Top' || key === 'lane1';
    if (!geometries[key]) {
      const [verts, faces] = data.meshes[key];
      const geo = geometries[key] = new T.BufferGeometry();
      geo.setAttribute('position', new T.BufferAttribute(buffer(verts,Float32Array),3));
      geo.setIndex(new T.BufferAttribute(buffer(faces,Uint16Array),1));
      if (engraved) {
        // The stamp exposes darker ply 3 mm below the face of the sheet.
        const points = geo.getAttribute('position');
        const tint = new T.BufferAttribute(new Float32Array(points.count * 3).fill(1), 3);
        for (let i = 0; i < points.count; i++) {
          if (points.getZ(i) === 9) tint.setXYZ(i, .56, .34, .2);
        }
        geo.setAttribute('color', tint);
      }
      if (ball) geo.computeVertexNormals();
      geo.computeBoundingBox();
    }
    // The fifth ball and the modular connector plates are both teal.
    const material = materials[role + color] ??= new T.MeshPhongMaterial({
      color:colors[color], shininess:ball?52:14, specular:ball?0x888888:0x111111,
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
    return {mesh, ball, origin:mesh.position.clone(), shift:new T.Vector3(...shift)};
  }

  const target = new T.Vector3(), bounds = new T.Box3();
  const mode = $('mode');
  const gap = $('amount'), balls = $('show'), play = $('play');
  let parts, lanes, meshes = [], direction;
  const pocket = 400, radius = 40, rollTime = 1650, beat = 500;
  let navigation, frame, nextBeat, nextLane;

  // A faint mould line makes the rotation of a single-colour ball visible.
  const circle = new T.EllipseCurve(0, 0, radius, radius);
  const ring = new T.BufferGeometry().setFromPoints(circle.getPoints(96));
  const line = new T.LineBasicMaterial({color:0x301916, transparent:true, opacity:.23, depthWrite:false});
  // Half of a lane, mirrored at the centre. Find the closest point
  // on the taper from the straight rail to the lip of the circular cutout.
  function support(x, sheetZ, halfWidth, neck, pocketRadius) {
    const end = pocket - Math.sqrt(pocketRadius ** 2 - neck ** 2);
    const dx = end - 250, dy = neck - halfWidth;
    const u = T.MathUtils.clamp(((x - 250) * dx - halfWidth * dy) / (dx * dx + dy * dy), 0, 1);
    const taper = Math.hypot(x - 250 - u * dx, halfWidth + u * dy);
    const distance = x < 250 ? Math.min(halfWidth, taper) : taper;
    return sheetZ + Math.sqrt(Math.max(0, radius ** 2 - distance ** 2));
  }
  // Both designs have the same slots. Measure the rise from the starting
  // pocket so it works at any stack height, with or without connectors.
  function rise(x) {
    const centre = Math.max(support(Math.abs(x), 0, 30, 18, 35), support(Math.abs(x), 12, 40, 26, 40));
    return centre - Math.sqrt(radius ** 2 - 35 ** 2);
  }
  function place(lane) {
    const {mesh, origin, shift, position} = lane;
    mesh.position.copy(origin).addScaledVector(shift, gap.valueAsNumber / 100);
    mesh.position.x = position;
    mesh.position.z += rise(position);
    mesh.rotation.y = position / radius;
  }

  function pattern(on) {
    nextBeat = on ? performance.now() : null;
    nextLane = 0;
    play.textContent = on ? 'Stop pattern' : 'Play pattern';
    if (on && !frame) frame = requestAnimationFrame(animate);
  }
  function roll(lane, now) {
    if (!balls.checked || lane.start != null) return;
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
    display.renderBounds(bounds, target, 1300);
  }
  function update() {
    const t = gap.valueAsNumber/100;
    $('gap').textContent = mode ? gap.value+'%' : Number((40*t).toFixed(1))+' mm';
    gap.setAttribute('aria-valuetext',$('gap').textContent);
    play.disabled = !balls.checked;
    bounds.makeEmpty();
    for (const {mesh,ball,origin,shift} of parts) {
      mesh.visible = !ball || balls.checked;
      mesh.position.copy(origin).addScaledVector(shift,t);
      // Frame the full range of motion once, independent of ball rotation.
      if (ball) mesh.position.z += rise(pocket - Math.sqrt(40 ** 2 - 26 ** 2));
      bounds.union(mesh.geometry.boundingBox.clone().translate(mesh.position));
    }
    lanes.forEach(place);
    bounds.getCenter(target);
    draw();
  }
  function reset() {
    pattern(false);
    cancelAnimationFrame(frame);
    frame = null;
    navigation.cancel();
    display.resetPan();
    gap.value = 0;
    for (const lane of lanes) {
      lane.start = null;
      lane.position = lane.origin.x;
    }
    balls.checked = true;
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

  play.onclick = () => pattern(nextBeat == null);
  balls.onchange = () => {
    if (!balls.checked) pattern(false);
    update();
  };
  gap.oninput = update;
  const ray = new T.Raycaster(), pointer = new T.Vector2();
  function pick(e) {
    if (!balls.checked) return;
    const rect = canvas.getBoundingClientRect();
    pointer.set(2 * (e.clientX - rect.left) / rect.width - 1, 1 - 2 * (e.clientY - rect.top) / rect.height);
    ray.setFromCamera(pointer,camera);
    const hit = ray.intersectObjects(meshes, false)[0];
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

  return {draw, reset, actions,
    start(input) {
      navigation = input;
      choose(mode ? mode.value : 'compact');
    }
  };
}
