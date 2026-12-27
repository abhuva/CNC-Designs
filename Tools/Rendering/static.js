// The default inspection viewer accepts indexed triangles and row-major transforms.
function createProject({T, data, scene, display, orbit}) {
  const geometries = new Map(), materials = new Map();
  const group = new T.Group();
  for (const [key, color, transform] of data.parts) {
    if (!geometries.has(key)) {
      const [points, faces] = data.meshes[key];
      const geometry = new T.BufferGeometry();
      geometry.setAttribute('position', new T.Float32BufferAttribute(points.flat(), 3));
      geometry.setIndex(faces.flat());
      geometries.set(key, geometry);
    }
    if (!materials.has(color)) {
      materials.set(color, new T.MeshStandardMaterial({color, flatShading:true, side:T.DoubleSide}));
    }
    const mesh = new T.Mesh(geometries.get(key), materials.get(color));
    mesh.applyMatrix4(new T.Matrix4().set(...transform.flat()));
    display.outline(mesh);
    group.add(mesh);
  }
  scene.add(group);
  const bounds = new T.Box3().setFromObject(group);
  const target = bounds.getCenter(new T.Vector3());
  function draw() {
    display.renderBounds(bounds, target);
  }
  function reset() {
    Object.assign(orbit, {yaw: -.48, pitch: .6, zoom: 1});
    draw();
  }
  return {start: reset, reset, draw};
}
