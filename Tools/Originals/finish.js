// The assembled v2 preview shares the CAD surfaces and poses with Inspect.
function createFinish(T, data, redraw) {
  const sheets = new Map(), balls = new Map();
  const paint = {coat:{value:new T.Color()}, lettering:{value:new T.Color()}, accent:{value:new T.Color()}};
  const centres = Array.from({length:5}, () => new T.Vector3());
  const count = {value:0};
  const timber = new T.MeshStandardMaterial();
  const halfWidth = {value:0};
  // Rob Tuytel, Plywood (CC0), https://polyhaven.com/a/plywood
  const grain = new T.TextureLoader().load(data.grain, () => {
    timber.map = grain;
    timber.needsUpdate = true;
    redraw();
  });
  grain.wrapS = grain.wrapT = T.RepeatWrapping;
  grain.anisotropy = 4;
  grain.colorSpace = T.SRGBColorSpace;

  // Use the photograph on both faces. On cuts, alternate the grain at each ply.
  // Position in assembly space keeps the ball contact shading in sync during a roll.
  timber.onBeforeCompile = shader => {
    Object.assign(shader.uniforms,paint);
    shader.uniforms.centres = {value:centres};
    shader.uniforms.ballCount = count;
    shader.uniforms.halfWidth = halfWidth;
    const varyings = `varying vec3 assembly;
      varying vec3 localPoint;
      varying float endGrain;
      varying float pigment;
    `;
    shader.vertexShader = 'attribute float ink;\n' + varyings + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      pigment = ink;
      assembly = (modelMatrix * vec4(position, 1.)).xyz;
      localPoint = position;
      endGrain = 1. - abs(normal.z);
    `);
    shader.fragmentShader = varyings + `
      uniform vec3 centres[5];
      uniform int ballCount;
      uniform float halfWidth;
      uniform vec3 coat, lettering, accent;
    ` + shader.fragmentShader.replace('#include <map_fragment>', `
      // Code 3 is the recessed version label. Leave the wood exposed there.
      if (pigment < .5 || pigment > 2.5) {
        vec3 wood = vec3(.79, .55, .30);
        #ifdef USE_MAP
          // Each separate piece has its own strip of veneer.
          vec3 origin = assembly - localPoint;
          vec2 uv = (assembly.xy + vec2(origin.y * 1.73, origin.x * .21 + origin.z * 6.)) / vec2(710., 490.);
          if (endGrain > .5) uv = vec2(assembly.x + assembly.y, assembly.z * 3.) / 490.;
          vec3 sampleWood = texture2D(map, uv).rgb;
          wood += (sampleWood - vec3(.286,.165,.082)) * vec3(1.05,1.20,1.35);
        #endif
        if (endGrain > .5) {
          float ply = localPoint.z * .75;
          float width = max(.01, fwidth(ply));
          float stripe = cos(3.141593 * (ply - .5));
          float line = 1. - smoothstep(.015,.07 + width * .5,abs(fract(ply + .5) - .5));
          float detail = 1. - smoothstep(.35,1.5,width);
          wood *= vec3(.81,.72,.61) * (1. + detail * (.19 * stripe - .29 * line));
          // A slight change in tone at each glue joint, even at a distance.
          float edge = min(localPoint.z, 12. - localPoint.z);
          wood *= .82 + .18 * smoothstep(0., .45 + width * .7, edge);
        } else {
          // The slight rounding from sanding catches light along the joins.
          vec2 toEdge = vec2(480., halfWidth) - abs(localPoint.xy);
          float d = min(toEdge.x, toEdge.y);
          float pixel = max(.1, fwidth(d));
          wood *= 1. - .43 * (1. - smoothstep(0., .45 + pixel * .7, d)) / max(1., pixel);
          wood *= 1. + .10 * (1. - smoothstep(.0, .7, abs(d - .85))) / max(1., pixel);
        }
        diffuseColor.rgb *= pigment > 2.5 ? wood : coat * (.86 + .18*wood.r);
      } else {
        diffuseColor.rgb *= abs(pigment - 2.) < .5 ? accent : lettering;
      }
      #ifdef USE_SHADOWMAP
        for (int i=0; i<5; i++) {
          if (i >= ballCount) break;
          float d = distance(assembly, centres[i]);
          diffuseColor.rgb *= .41 + .59 * smoothstep(39., 68., d);
        }
      #endif
    `);
    // Two overhead panels reflected in gloss. The lights stay in the room as
    // the camera turns, so the highlight moves over the painted surface.
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
      vec3 worldNormal = inverseTransformDirection(normal, viewMatrix);
      vec3 towardEye = normalize(cameraPosition - assembly);
      vec3 ray = reflect(-towardEye, worldNormal);
      vec2 panel = assembly.xy + ray.xy * (1400. - assembly.z) / max(ray.z, .01);
      float blur = 900. * roughness * roughness;
      vec2 distanceToLight = abs(abs(panel) - vec2(640.,1360.)) - vec2(690.,94.);
      float reflection = 1. - smoothstep(-blur,blur,max(distanceToLight.x,distanceToLight.y));
      float fresnel = .04 + .96 * pow(1. - clamp(dot(towardEye,worldNormal),0.,1.),5.);
      outgoingLight += vec3(1.,.99,.96) * reflection * fresnel *
        (1. - smoothstep(.18,.76,roughness)) * smoothstep(.04,.3,ray.z) * 4.;
      #include <opaque_fragment>
    `);
  };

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
    // Duplicate vertices at the lips so colour stops exactly at the cut.
    const geo = source.toNonIndexed();
    geo.computeVertexNormals();
    if (key === 'Top') smoothRoundover(geo, source);
    const ink = data.inks[key] && atob(data.inks[key]);
    const index = source.index.array;
    const codes = new Uint8Array(index.length);
    for (let i=0; i<index.length; i+=3) {
      const code = ink && (ink.charCodeAt(index[i]) || ink.charCodeAt(index[i+1]) || ink.charCodeAt(index[i+2]));
      if (code) codes.fill(code, i, i+3);
    }
    geo.setAttribute('ink', new T.BufferAttribute(codes,1));
    geo.computeBoundingBox();
    halfWidth.value = geo.boundingBox.max.y;
    sheets.set(key, geo);
    return geo;
  }

  // A soft contact shadow follows the actual rail footprint. The plane faces up
  // so it disappears when the viewer turns the model over.
  function tableShadow(base) {
    const p = base.attributes.position;
    const canvas = document.createElement('canvas');
    const size = base.boundingBox.getSize(new T.Vector3());
    canvas.width = size.x + 160;
    canvas.height = size.y + 160;
    const ctx = canvas.getContext('2d');
    ctx.translate(canvas.width/2, canvas.height/2);
    ctx.scale(1,-1);
    ctx.fillStyle = 'white';
    ctx.beginPath();
    for (let i=0; i<p.count; i+=3) {
      if (p.getZ(i)!==12 || p.getZ(i+1)!==12 || p.getZ(i+2)!==12) continue;
      ctx.moveTo(p.getX(i), p.getY(i));
      ctx.lineTo(p.getX(i+1), p.getY(i+1));
      ctx.lineTo(p.getX(i+2), p.getY(i+2));
      ctx.closePath();
    }
    for (const [radius, opacity] of [[19,.33], [5,.42]]) {
      ctx.filter = 'blur('+radius+'px)';
      ctx.globalAlpha = opacity;
      ctx.fill();
    }
    const shadow = new T.Mesh(new T.PlaneGeometry(canvas.width, canvas.height),
      new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas), color:0x382616,
        transparent:true, depthWrite:false}));
    shadow.position.z = -2.75;
    return shadow;
  }

  // SJ6115 envelope, Ø15.9 × 4.75 mm. Model a rounded rim and recessed centre.
  const profile = [[0,-2.36],[6,-2.36],[6.35,-2.65],[6.6,-2.75],[7.35,-2.75],
    [7.75,-2.58],[7.95,-2.22],[7.95,1.8],[7.75,2],[0,2]];
  const foot = new T.LatheGeometry(profile.map(p => new T.Vector2(...p)), 48);
  foot.rotateX(Math.PI/2);
  const rubber = new T.MeshStandardMaterial({color:0x232327,roughness:.86});
  const pin = new T.MeshStandardMaterial({color:0xc79b69,roughness:.8,flatShading:true});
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
        shadow ??= tableShadow(shape);
        const contact = shadow.clone();
        contact.customDepthMaterial = new T.MeshDepthMaterial({visible:false});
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
  }, configure(lanes, {ground, blue, orange, sheen, colours}) {
    paint.coat.value.set(ground);
    paint.lettering.value.set(blue);
    paint.accent.value.set(orange);
    pin.color.set(ground);
    timber.roughness = pin.roughness = sheen === 'gloss' ? .24 : .68;
    count.value = lanes.length;
    lanes.forEach(({mesh}, i) => {
      centres[i] = mesh.position;
      mesh.material.color.set(colours[i]);
    });
  }};
}
