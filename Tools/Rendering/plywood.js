// One grain texture for all painted parts. Each paint can have its own tint.
function createPlywood(T, data, redraw) {
  const paints = [];
  const centres = Array.from({length:5}, () => new T.Vector3());
  const count = {value:0};
  const halfWidth = {value:0};
  // Rob Tuytel, Plywood (CC0), https://polyhaven.com/a/plywood
  const grain = new T.TextureLoader().load(data.grain, () => {
    for (const paint of paints) {
      paint.map = grain;
      paint.needsUpdate = true;
    }
    redraw();
  });
  grain.wrapS = grain.wrapT = T.RepeatWrapping;
  grain.anisotropy = 4;
  grain.colorSpace = T.SRGBColorSpace;

  // Use the photograph on both faces. On cuts, alternate the grain at each ply.
  // Position in assembly space keeps the ball contact shading in sync during a roll.
  function shade(shader) {
    shader.uniforms.centres = {value:centres};
    shader.uniforms.ballCount = count;
    shader.uniforms.halfWidth = halfWidth;
    const varyings = `varying vec3 assembly;
      varying vec3 localPoint;
      varying float endGrain;
    `;
    shader.vertexShader = varyings + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      assembly = (modelMatrix * vec4(position, 1.)).xyz;
      localPoint = position;
      endGrain = 1. - abs(normal.z);
    `);
    shader.fragmentShader = varyings + `
      uniform vec3 centres[5];
      uniform int ballCount;
      uniform float halfWidth;
      uniform float stockThickness;
    ` + shader.fragmentShader.replace('#include <map_fragment>', `
      vec3 wood = vec3(.79, .55, .30);
      #ifdef USE_MAP
        // Each separate piece has its own strip of veneer.
        vec3 origin = assembly - localPoint;
        vec2 uv = (assembly.xy + vec2(origin.y * 1.73, origin.x * .21 + origin.z * 6.)) / vec2(710., 490.);
        if (endGrain > .5) uv = vec2(assembly.x + assembly.y, assembly.z * 3.) / 490.;
        // Moving and upright parts keep their grain in local sheet coordinates.
        if (halfWidth == 0.) {
          uv = localPoint.xy / vec2(710.,490.);
          if (endGrain > .5) uv = vec2(localPoint.x + localPoint.y,localPoint.z * 3.) / 490.;
        }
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
        float edge = min(localPoint.z, stockThickness - localPoint.z);
        wood *= .82 + .18 * smoothstep(0., .45 + width * .7, edge);
      } else if (halfWidth > 0.) {
        // The slight rounding from sanding catches light along the joins.
        vec2 toEdge = vec2(480., halfWidth) - abs(localPoint.xy);
        float d = min(toEdge.x, toEdge.y);
        float pixel = max(.1, fwidth(d));
        wood *= 1. - .43 * (1. - smoothstep(0., .45 + pixel * .7, d)) / max(1., pixel);
        wood *= 1. + .10 * (1. - smoothstep(.0, .7, abs(d - .85))) / max(1., pixel);
      }
      // Recesses use the same coat. Their shape and the lights reveal the lettering.
      diffuseColor.rgb *= .86 + .18*wood.r;
      #ifdef USE_SHADOWMAP
        for (int i=0; i<5; i++) {
          if (i >= ballCount) break;
          float d = distance(assembly, centres[i]);
          diffuseColor.rgb *= .41 + .59 * smoothstep(39., 68., d);
        }
      #endif
    `);
  }
  function material(thickness = 12) {
    const paint = new T.MeshStandardMaterial({roughness:.86,side:T.DoubleSide,shadowSide:T.BackSide});
    paint.onBeforeCompile = shader => {
      shader.uniforms.stockThickness = {value:thickness};
      shade(shader);
    };
    paints.push(paint);
    return paint;
  }
  return {material, centres, count, halfWidth};
}

// A soft contact shadow follows the actual rail footprint. The plane faces up
// so it disappears when the viewer turns the model over.
function tableShadow(T, base) {
  const p = base.attributes.position;
  const canvas = document.createElement('canvas');
  const size = base.boundingBox.getSize(new T.Vector3());
  const centre = base.boundingBox.getCenter(new T.Vector3());
  canvas.width = size.x + 160;
  canvas.height = size.y + 160;
  const ctx = canvas.getContext('2d');
  ctx.translate(canvas.width/2, canvas.height/2);
  ctx.scale(1,-1);
  ctx.translate(-centre.x, -centre.y);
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
  shadow.position.set(centre.x,centre.y,-2.75);
  shadow.customDepthMaterial = new T.MeshDepthMaterial({visible:false});
  return shadow;
}
