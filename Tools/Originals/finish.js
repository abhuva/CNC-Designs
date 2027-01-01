// The assembled v2 preview shares the CAD surfaces and poses with Inspect.
function createFinish(T, data, redraw) {
  const sheets = new Map(), balls = new Map();
  const {material, centres, count, halfWidth} = createPlywood(T, data, redraw);
  const timber = material();
  function smoothRoundover(geo, source) {
    // The top edge is a quarter circle with radius half the sheet thickness.
    // Smooth only its sloped triangles. The lettering and support edges stay crisp.
    const {position, normal} = geo.attributes;
    const radius = source.boundingBox.max.z / 2;
    const index = source.index.array;
    const directions = new Map();
    for (let i=0; i<index.length; i++) {
      const z = normal.getZ(i);
      if (z <= .001 || z >= .9999) continue;
      if (!directions.has(index[i])) directions.set(index[i], new T.Vector2());
      const direction = directions.get(index[i]);
      direction.x += normal.getX(i);
      direction.y += normal.getY(i);
    }
    for (let i=0; i<index.length; i++) {
      const direction = directions.get(index[i]);
      if (!direction) continue;
      const z = T.MathUtils.clamp(position.getZ(i) / radius - 1, 0, 1);
      const scale = Math.sqrt(1 - z*z) / direction.length();
      normal.setXYZ(i, direction.x * scale, direction.y * scale, z);
    }
  }

  function plywood(key, source) {
    if (sheets.has(key)) return sheets.get(key);
    // Keep the wall normals distinct from the flat faces at each cut.
    const geo = source.toNonIndexed();
    geo.computeVertexNormals();
    if (key === 'Top') smoothRoundover(geo, source);
    geo.computeBoundingBox();
    halfWidth.value = geo.boundingBox.max.y;
    sheets.set(key, geo);
    return geo;
  }

  // SJ6115 envelope, Ø15.9 × 4.75 mm. Model a rounded rim and recessed centre.
  const profile = [[0,-2.36],[6,-2.36],[6.35,-2.65],[6.6,-2.75],[7.35,-2.75],
    [7.75,-2.58],[7.95,-2.22],[7.95,1.8],[7.75,2],[0,2]];
  const foot = new T.LatheGeometry(profile.map(p => new T.Vector2(...p)), 48);
  foot.rotateX(Math.PI/2);
  const rubber = new T.MeshStandardMaterial({color:0x232327,roughness:.86});
  const pin = new T.MeshStandardMaterial({color:0xc79b69,roughness:timber.roughness,flatShading:true});
  const sphere = new T.SphereGeometry(40,64,40);
  sphere.computeBoundingBox();
  function stageBall(color) {
    const material = new T.MeshStandardMaterial({color, roughness:.32});
    material.onBeforeCompile = shader => {
      shader.vertexShader = 'varying float seam; varying float height;\n' +
        shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          seam = dot(position, vec3(0., -.523, .852));
          height = (modelMatrix * vec4(position,1.)).z;
        `);
      shader.fragmentShader = 'varying float seam; varying float height;\n' +
        shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          float w = max(.18, fwidth(seam));
          diffuseColor.rgb *= 1. - .24 * (1. - smoothstep(.10,.22+w,abs(seam)));
          #ifdef USE_SHADOWMAP
            diffuseColor.rgb *= .48 + .52 * smoothstep(8., 50., height);
          #endif
        `);
    };
    return material;
  }
  let shadow;
  function prepare(mesh, key) {
    const {geometry, material} = mesh;
    const role = mesh.userData.role;
    if (role === 'magnet') return;
    const details = mesh.children.slice();
    const fitted = [];
    let surface, shape = geometry;
    if (role === 'wood') {
      shape = plywood(key, geometry);
      surface = timber;
      if (key === 'Bottom') {
        shadow ??= tableShadow(T, shape);
        const contact = shadow.clone();
        contact.customDepthMaterial = shadow.customDepthMaterial;
        fitted.push(contact);
        for (const [x,y] of data.feet) {
          const pad = new T.Mesh(foot,rubber);
          pad.userData.role = 'foot';
          pad.position.set(x,y,0);
          fitted.push(pad);
        }
        mesh.add(...fitted);
      }
    } else if (role === 'ball') {
      shape = sphere;
      if (!balls.has(material)) balls.set(material, stageBall(material.color));
      surface = balls.get(material);
    } else surface = pin;
    return on => {
      mesh.material = on ? surface : material;
      mesh.geometry = on ? shape : geometry;
      for (const item of details) item.visible = !on;
      for (const item of fitted) item.visible = on;
    };
  }
  return {prepare, setShadows(enabled) {
    if (shadow) shadow.material.visible = enabled;
  }, configure(lanes, {ground, colours}) {
    timber.color.set(ground);
    pin.color.copy(timber.color);
    count.value = lanes.length;
    lanes.forEach(({mesh}, i) => {
      centres[i] = mesh.position;
      mesh.material.color.set(colours[i]);
    });
  }};
}
