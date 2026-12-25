const T = THREE, $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
let renderer;
try {
  renderer = new T.WebGLRenderer({canvas, antialias:true, alpha:true});
} catch {
  canvas.hidden = $('controls').hidden = $('reset').hidden = true;
  $('fallback').hidden = false;
  $('guide').textContent = 'Static preview · Enable WebGL for rotation';
}
if (renderer) start();

function start() {
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(29, 1, 10, 12000);
  camera.up.set(0,0,1);
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  const light = createLighting(T, renderer, scene, draw);
  const colors = {Maple:0xe9bd87,Honey:0xb77743,Walnut:0x804729,Red:0xd63927,Green:0x1b8c5a,Blue:0x2678b6,Teal:0x087b7c,Gold:0xf9ac27};
  const geometries = {}, materials = {}, edges = {};
  const seam = new T.LineBasicMaterial({color:0x492c1b, transparent:true, opacity:.38, depthWrite:false});
  function buffer(encoded, Type) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    return new Type(bytes.buffer);
  }
  const parts = data.parts.map(([key,color,mat,shift,role]) => {
    const ball = role === 'ball';
    if (!geometries[key]) {
      const [verts, faces] = data.meshes[key];
      const geo = geometries[key] = new T.BufferGeometry();
      geo.setAttribute('position', new T.BufferAttribute(buffer(verts,Float32Array),3));
      geo.setIndex(new T.BufferAttribute(buffer(faces,Uint16Array),1));
      if (ball) geo.computeVertexNormals();
      geo.computeBoundingBox();
    }
    const material = materials[color] ??= new T.MeshPhongMaterial({
      color:colors[color], shininess:ball?52:14, specular:ball?0x888888:0x111111,
      flatShading:!ball, side:T.DoubleSide, shadowSide:T.BackSide,
      polygonOffset:role==='wood', polygonOffsetUnits:4
    });
    const mesh = new T.Mesh(geometries[key], material);
    mesh.castShadow = mesh.receiveShadow = true;
    if (role === 'wood') {
      edges[key] ??= new T.EdgesGeometry(mesh.geometry, 38);
      mesh.add(new T.LineSegments(edges[key], seam));
    }
    mesh.applyMatrix4(new T.Matrix4().set(...mat.flat()));
    scene.add(mesh);
    return {mesh, ball, origin:mesh.position.clone(), shift:new T.Vector3(...shift)};
  });

  const target = new T.Vector3(), bounds = new T.Box3(), corner = new T.Vector3();
  const [x,y,z] = data.direction;
  const gap = $('amount'), balls = $('show'), pos = $('pos');
  let yaw, pitch, drag, aligned, zoom;

  function draw() {
    const w=canvas.clientWidth, h=canvas.clientHeight;
    if (!w || !h) return;
    camera.aspect = w/h;
    camera.position.set(Math.cos(pitch)*Math.sin(yaw), -Math.cos(pitch)*Math.cos(yaw), Math.sin(pitch));
    camera.lookAt(0,0,0);
    // Fit the near and far corners directly in the perspective frustum.
    const inverse = camera.quaternion.clone().invert();
    const tangent = Math.tan(T.MathUtils.degToRad(camera.fov/2));
    let distance = 0;
    for (let i=0; i<8; i++) {
      corner.set(i&1?bounds.max.x:bounds.min.x, i&2?bounds.max.y:bounds.min.y, i&4?bounds.max.z:bounds.min.z);
      corner.sub(target).applyQuaternion(inverse);
      distance = Math.max(distance, corner.z + Math.max(Math.abs(corner.x)/camera.aspect,Math.abs(corner.y))/tangent);
    }
    camera.position.multiplyScalar(distance*1.1).add(target);
    camera.zoom = zoom;
    camera.updateProjectionMatrix();
    light(camera,target);
    seam.visible = renderer.shadowMap.enabled;
    renderer.render(scene,camera);
  }
  function update() {
    const t = gap.valueAsNumber/100;
    $('gap').textContent = Number((40*t).toFixed(1))+' mm';
    gap.setAttribute('aria-valuetext',$('gap').textContent);
    $('distance').textContent = aligned ? pos.value+' mm' : 'Staggered';
    pos.setAttribute('aria-valuetext',$('distance').textContent);
    bounds.makeEmpty();
    for (const {mesh,ball,origin,shift} of parts) {
      mesh.visible = !ball || balls.checked;
      mesh.position.copy(origin).addScaledVector(shift,t);
      if (ball && aligned) mesh.position.x = pos.valueAsNumber;
      mesh.updateMatrix();
      bounds.union(mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrix));
    }
    bounds.getCenter(target);
    draw();
  }
  function reset() {
    yaw = Math.atan2(x,-y);
    pitch = Math.atan2(z,Math.hypot(x,y));
    zoom = 1;
    gap.value = pos.value = 0;
    aligned = false;
    balls.checked = true;
    update();
  }
  $('reset').onclick = reset;
  pos.oninput = () => {aligned=true; update()};
  balls.onchange = gap.oninput = update;
  function turn(dx,dy,scale=1) {
    yaw += dx;
    pitch = T.MathUtils.clamp(pitch+dy, -1.5707, 1.5707);
    zoom = T.MathUtils.clamp(zoom*scale, .5, 6);
    draw();
  }
  canvas.onpointerdown = e => {
    if (drag) return;
    canvas.setPointerCapture(e.pointerId);
    drag = e;
  };
  canvas.onpointermove = e => {
    if (e.pointerId!==drag?.pointerId) return;
    turn((drag.clientX-e.clientX)*.009,(e.clientY-drag.clientY)*.009);
    drag = e;
  };
  canvas.onlostpointercapture = () => {drag=null};
  canvas.onwheel = e => {e.preventDefault(); turn(0,0,Math.exp(-e.deltaY*.001))};
  canvas.onkeydown = e => {
    const keys = {ArrowRight:[.13,0],ArrowLeft:[-.13,0],ArrowUp:[0,.13],ArrowDown:[0,-.13],'+':[0,0,1.15],'-':[0,0,.87]};
    if (Object.hasOwn(keys,e.key)) {e.preventDefault();turn(...keys[e.key])}
  };
  renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
  reset();
  new ResizeObserver(() => {
    renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
    draw();
  }).observe(canvas);
}
