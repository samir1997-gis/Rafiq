// h12-tawakkul: the 3D night desert. Everything is a pure function of time: update(t), with the shot times in window.TM (from build.py).
import * as THREE from "three";
const M = window.MESHES, TM = window.TM, V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const eo = (a, d, t) => 1 - Math.pow(1 - cl((t - a) / d), 3);                                   // ease out (entrances)
const io = (a, d, t) => { const x = cl((t - a) / d); return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
const back = (a, d, t) => { const x = cl((t - a) / d) - 1, c = 1.5; return 1 + (c + 1) * x * x * x + c * x * x; };

const cv = document.getElementById("gl"), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, 1080 / 1920, .1, 900);
S.fog = new THREE.FogExp2(0x16323a, .012);

// value noise, for the dunes and the textures
const H = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const N = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  return mix(mix(H(i, j), H(i + 1, j), u), mix(H(i, j + 1), H(i + 1, j + 1), u), v); };
const FARM = 70;                                                                                // the planting scenes sit 70 m along
function ground(x, z) {
  const d = Math.min(Math.hypot(x, z - 1), Math.hypot(x - FARM, z - 1)), far = ss(9, 34, d);
  const w = z + 9 * N(x * .03, z * .03) + x * .22, r = 1 - Math.abs(Math.sin(w * .115)), r2 = 1 - Math.abs(Math.sin(w * .21 + x * .07 + 2));
  return .10 * N(x * .5, z * .5) + .05 * N(x * 1.7, z * 1.7) - .07 + far * (5.2 * Math.pow(r, 1.7) * (.45 + .8 * N(x * .02 + 7, z * .02)) + 1.6 * r2 * r2 - .8);
}
function canvasTex(n, f, rep) {
  const c = document.createElement("canvas"); c.width = c.height = n; const g = c.getContext("2d"), im = g.createImageData(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = f(x / n, y / n) * 255, k = (y * n + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = v; im.data[k + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t;
}
const PI2 = Math.PI * 2;
const ripple = canvasTex(1024, (u, v) => { const w = .9 * Math.sin(PI2 * (u * 2 + .3 * Math.sin(PI2 * v))) + .5 * Math.sin(PI2 * (3 * u - 2 * v)) + .3 * Math.sin(PI2 * (5 * u + v));
  const s = .5 + .5 * Math.sin(PI2 * v * 16 + w * 1.5); return .72 * Math.pow(s, .7) + .28 * H(Math.floor(u * 1024), Math.floor(v * 1024)); }, 1);
const G = new THREE.PlaneGeometry(320, 230, 520, 380); G.rotateX(-Math.PI / 2); G.translate(35, 0, -88);
{ const p = G.attributes.position, uv = G.attributes.uv; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, ground(x, z)); uv.setXY(i, x / 2.6, z / 2.6); } G.computeVertexNormals(); }
const sand = new THREE.MeshStandardMaterial({ color: 0xc79a68, roughness: .95, bumpMap: ripple, bumpScale: 1.5 });
const sandFar = new THREE.MeshStandardMaterial({ color: 0xc79a68, roughness: .95, bumpMap: ripple, bumpScale: .5 });
const land = new THREE.Mesh(G, sandFar); land.receiveShadow = true; S.add(land);
const G2 = new THREE.PlaneGeometry(24, 16, 300, 200);                                             // finer sand where the camera is close
const near = [0, FARM].map(cx => { const g = G2.clone(); g.rotateX(-Math.PI / 2); g.translate(cx, 0, 2); const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, ground(x, z) + .012 + .02 * N(x * 6, z * 6)); uv.setXY(i, x / 2.6, z / 2.6); } g.computeVertexNormals();
  const m = new THREE.Mesh(g, sand); m.receiveShadow = true; S.add(m); return m; });

// the sky: night with stars and a big moon, turning to sunrise as uDay goes 0 → 1
const skyU = { uDay: { value: 0 }, uMoon: { value: V(-.1, .2, -1).normalize() }, uSun: { value: V(.1, 0, -1).normalize() }, uT: { value: 0 }, uMoonR: { value: .062 } };
S.add(new THREE.Mesh(new THREE.SphereGeometry(600, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
  vertexShader: "varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); }",
  fragmentShader: `varying vec3 d; uniform float uDay, uT, uMoonR; uniform vec3 uMoon, uSun;
  float h(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
  float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
  void main(){ vec3 v = normalize(d); float y = max(v.y, 0.);
    vec3 night = mix(vec3(.020,.082,.098), vec3(.0035,.012,.022), pow(smoothstep(0., .55, y), .75));
    vec3 day = mix(vec3(.95,.33,.07), vec3(.62,.25,.10), smoothstep(0., .16, y)); day = mix(day, vec3(.035,.13,.16), smoothstep(.10, .48, y));
    vec3 g = floor(v * 210.); float s = h(g); vec2 q = vec2(length(fract(v * 210.) - .5)); float st = step(.9965, s) * smoothstep(.42, .0, q.x) * (.6 + .4 * sin(uT * 2.5 + s * 9000.));
    night += st * vec3(.95,.92,.8) * smoothstep(.02, .3, y) * 1.4;
    float band = n3(v * 3. + 4.) * n3(v * 9.); night += vec3(.004,.016,.019) * smoothstep(.15, .6, band);
    float a = acos(clamp(dot(v, uMoon), -1., 1.)); float disc = smoothstep(uMoonR, uMoonR * .975, a);
    vec3 mv = v / uMoonR; float cr = .30 + .55 * smoothstep(.25, .62, n3(mv * 1.7 + 3.) * .7 + n3(mv * 4.) * .3) + .16 * n3(mv * 11.); cr *= .62 + .38 * sqrt(max(0., 1. - pow(a / uMoonR, 2.)));
    disc *= 1. - smoothstep(0., .5, uDay); night *= 1. - uDay * .5; night = mix(night, vec3(1.0,.86,.60) * cr * .95, disc); night += vec3(.55,.52,.38) * (exp(-a * 7.) * .16 + exp(-max(a - uMoonR, 0.) * 26.) * .16) * (1. - disc);
    float b = acos(clamp(dot(v, uSun), -1., 1.)); day += vec3(1.,.62,.22) * (exp(-b * 5.) * .38 + exp(-b * 16.) * .9); day = mix(day, vec3(1.9,1.6,1.05), smoothstep(.052, .045, b));
    float c = n3(vec3(v.x * 5., v.y * 26., v.z * 5.) + uT * .01); day += vec3(.42,.15,.04) * smoothstep(.5, .8, c) * smoothstep(.45, .1, y);
    gl_FragColor = vec4(mix(night, day, uDay), 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }` })));

const hemi = new THREE.HemisphereLight(0x6fa3a8, 0x3a2a1c, .75); S.add(hemi);
const key = new THREE.DirectionalLight(0xcfe4dc, 2.4); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0006; key.shadow.normalBias = .03; key.shadow.radius = 5;
Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 50 }); S.add(key, key.target);
const fill = new THREE.DirectionalLight(0xffc98a, .5); S.add(fill, fill.target);
const lamp = new THREE.PointLight(0xffa445, 9, 11, 1.7); S.add(lamp);

// the sculpted models
const dec = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
const geo = k => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(dec(M[k].p, Float32Array), 3)); g.setAttribute("normal", new THREE.BufferAttribute(dec(M[k].n, Float32Array), 3));
  g.setIndex(new THREE.BufferAttribute(dec(M[k].i, Uint32Array), 1)); return g; };
const GEO = Object.fromEntries(Object.keys(M).map(k => [k, geo(k)]));
const NOISE = `float hh(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7))) * 43758.5453); }
 float nn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
function mat(color, frag, o = {}) {                                                              // a standard material with its own surface: colour from the model's position
  const m = new THREE.MeshStandardMaterial({ color, roughness: .85, ...o });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vP;").replace("#include <begin_vertex>", `#include <begin_vertex>\nvP = position;\n${o.userData?.vert || ""}`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vP;\n${NOISE}`).replace("#include <color_fragment>", `#include <color_fragment>\n${frag}`); };
  m.customProgramCacheKey = () => frag + (o.userData?.vert || ""); return m;
}
const fur = `float f = nn(vP * vec3(14., 38., 38.)) * .5 + nn(vP * vec3(40., 90., 90.)) * .5; diffuseColor.rgb *= .70 + .55 * f; diffuseColor.rgb *= mix(.66, 1.08, smoothstep(.5, 1.7, vP.y)); diffuseColor.rgb *= 1. - .55 * smoothstep(.09, .02, vP.y);`;
const INB = "smoothstep(-.60,-.585,p.x) * smoothstep(.43,.415,p.x) * smoothstep(1.30,1.315,p.y) * smoothstep(2.02,2.005,p.y)";
const camelMat = mat(0xb98352, `${fur} vec3 p = vP; float bl = ${INB};
  if (bl > .5) { float e = min(min(p.x + .60, .43 - p.x), min(p.y - 1.30, 2.02 - p.y)); vec3 c = vec3(.045,.17,.145); float u = (p.x + .6) / 1.03;
    float z = abs(fract(p.y * 6.5) - .5) * 2., tri = step(abs(fract(u * 9.) - .5) * 2., z); float row = mod(floor(p.y * 6.5), 3.);
    if (row == 1.) c = mix(c, vec3(.78,.50,.12), tri); if (row == 2.) c = mix(vec3(.42,.055,.035), vec3(.86,.78,.6), step(.72, z) * step(.5, fract(u * 18.)));
    if (e < .055) c = vec3(.80,.53,.14); if (e < .02) c = vec3(.35,.05,.03); diffuseColor.rgb = c * (.75 + .4 * nn(p * 130.)); }
  float eye = 1. - smoothstep(.022, .03, length(vec3(p.x - 1.725, p.y - 2.225, abs(p.z) - .115))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.01), eye);
  float ns = 1. - smoothstep(.010, .02, length(vec3((p.x - 2.035) * .6, p.y - 2.075, abs(p.z) - .04))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.05,.02,.01), ns);
  float hal = smoothstep(.022,.016, abs(p.x - 1.86 + (p.y - 2.05) * .25)) * step(1.5, p.x) + smoothstep(.02,.014, abs(p.y - 2.13 - (p.x - 1.7) * -.35)) * step(1.56, p.x) * step(p.x, 1.86); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.42,.055,.035), clamp(hal, 0., 1.));`,
  { userData: { vert: `{ vec3 p = position; float bl = ${INB}; transformed += normal * .028 * bl; }` } });
const legU = { uLeg: { value: [0, 0, 0, 0].map(() => new THREE.Vector2()) } };                 // per leg: hip and knee angle
const BEND = `{ float lx = position.x > 0. ? .55 : -.62; int li = (position.x > 0. ? 0 : 2) + (position.z > 0. ? 0 : 1); vec2 an = li == 0 ? uLeg[0] : li == 1 ? uLeg[1] : li == 2 ? uLeg[2] : uLeg[3];
  float near = 1. - smoothstep(.24, .46, abs(position.x - lx)), wh = smoothstep(1.62, 1.08, position.y) * near * smoothstep(.0, .06, abs(position.z)), wk = smoothstep(.84, .62, position.y) * near;
  float k = an.y * wk, h = an.x * wh; vec2 q = transformed.xy - vec2(lx, .73); q = vec2(q.x * cos(k) - q.y * sin(k), q.x * sin(k) + q.y * cos(k)) + vec2(lx, .73) - vec2(lx, 1.40); transformed.xy = vec2(q.x * cos(h) - q.y * sin(h), q.x * sin(h) + q.y * cos(h)) + vec2(lx, 1.40);
  #ifdef BENDN
  float a = h + k; vNormal = normalize(normalMatrix * vec3(normal.x * cos(a) - normal.y * sin(a), normal.x * sin(a) + normal.y * cos(a), normal.z));
  #endif
 }`;
const camDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); camDepth.onBeforeCompile = s => { Object.assign(s.uniforms, legU); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec2 uLeg[4];").replace("#include <begin_vertex>", "#include <begin_vertex>\n" + BEND); };
{ const f = camelMat.onBeforeCompile; camelMat.onBeforeCompile = s => { f(s); Object.assign(s.uniforms, legU); s.vertexShader = "#define BENDN\n" + s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec2 uLeg[4];").replace("vP = position;", "vP = position;").replace("#include <project_vertex>", BEND + "\n#include <project_vertex>"); }; }
const legMat = mat(0xab7646, fur.replace("mix(.62, 1.08, smoothstep(1.0, 1.7, vP.y))", ".95"));
const cloth = (c, c2) => mat(c, `float w = nn(vP * vec3(6., 2., 6.)) * .5 + nn(vP * 160.) * .5; diffuseColor.rgb *= .72 + .5 * w; ${c2 || ""}`, { roughness: .95 });
const HEAD = (x, y, z, r) => `{ vec3 hp = vP - vec3(${x}, ${y}, 0.); float c = cos(${r}), s = sin(${r}); hp.xy = vec2(hp.x * c + hp.y * s, -hp.x * s + hp.y * c); if (hp.y > -.33 && length(hp * vec3(1., .55, .8)) < ${z}) {
  float face = smoothstep(.050, .058, hp.x + .022) * (1. - smoothstep(.92, 1., length(vec2(hp.z / .078, (hp.y + .012) / .098)))); float th = atan(hp.z, hp.x); float wv = nn(vec3(th * 14., hp.y * 50., 1.));
  float st = smoothstep(.55, .6, abs(fract(hp.y * 11. + .1 * sin(th * 5.)) - .5) * 2.); vec3 sc = mix(vec3(.80,.73,.60), vec3(.40,.07,.05), (1. - st) * .35) * (.72 + .4 * wv);
  if (abs(hp.y - .070) < .013 && face < .5) sc = vec3(.02); diffuseColor.rgb = mix(sc, vec3(.30,.155,.085), face); } }`;
const SCARF = HEAD("0.0", "1.63", ".19", "0.0");
const mk = (k, m, p) => { const o = new THREE.Mesh(GEO[k], m); o.castShadow = o.receiveShadow = true; if (p) p.add(o); return o; };
const wood = mat(0x7a5232, "diffuseColor.rgb *= .55 + .8 * nn(vP * vec3(40., 4., 40.));"), stone = mat(0x8b7258, "diffuseColor.rgb *= .6 + .7 * nn(vP * 9.);");

const camel = new THREE.Group(); S.add(camel); const camBody = new THREE.Group(); camel.add(camBody); mk("camel", camelMat, camBody).customDepthMaterial = camDepth; const ctail = mk("tail", legMat, camBody);
const legs = [[.55, 1], [.55, -1], [-.62, 1], [-.62, -1]];
function walk(ph, amt) {                                                                         // a camel paces: both legs of one side together
  legs.forEach(([x, z], i) => { const p = ph + (z > 0 ? 0 : Math.PI) + (x < 0 ? .5 : 0); legU.uLeg.value[i].set(amt * .34 * Math.sin(p), -amt * .75 * Math.max(0, Math.cos(p))); });
  camBody.position.y = amt * .03 * Math.sin(ph * 2); camBody.rotation.z = amt * .018 * Math.sin(ph * 2 + 1); camBody.rotation.x = amt * .02 * Math.sin(ph); ctail.rotation.x = .08 * Math.sin(ph * .7);
}
function person(c, scarf) { const g = new THREE.Group(); S.add(g); mk("robe", cloth(c, scarf), g); g.arms = [1, -1].map(s => { const a = new THREE.Group(); a.position.set(.02, 1.31, .19 * s); g.add(a); mk("arm", cloth(c), a); mk("hand", handMat, a); return a; }); return g; }
const handMat = new THREE.MeshStandardMaterial({ color: 0x9a6a45, roughness: .8 });
const man = person(0xcbb58c, SCARF), farmer = person(0x3f7f70, SCARF);
const kneeler = mk("kneel", cloth(0x3f7f70, HEAD("0.40", "0.92", ".18", "-0.5")), S);
kneeler.arms = [1, -1].map(s => { const a = new THREE.Group(); a.position.set(.24, .70, .17 * s); kneeler.add(a); mk("arm", cloth(0x3f7f70), a); mk("hand", handMat, a); return a; });
const sleeper = mk("lying", cloth(0xc9ad7c, `{ float sb = smoothstep(.62, .70, abs(fract(vP.z * 9. + .25 * nn(vP * 5.)) - .5) * 2.); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20,.075,.05), sb * .8);
 if (abs(vP.y - .36 - (vP.x - .10) * -.62) < .045 && vP.x > -.12 && vP.x < .42) diffuseColor.rgb = vec3(.36,.05,.03); if ((vP.x < -.80 && vP.y < .26) || (vP.x < -.585 && vP.z > .0 && vP.y < .10) || (vP.x < .02 && vP.x > -.14 && vP.y > .40 && vP.y < .54 && abs(vP.z - .05) < .16 && vP.y > .43 - vP.x)) diffuseColor.rgb = vec3(.30,.155,.085); }
vec3 vQ = vP; { vec3 vP = vec3(-vQ.x, vQ.yz); ` + HEAD("-0.42", "0.99", ".19", ".25") + ` }`), S);

const backrock = mk('rock', stone, S); backrock.position.set(FARM - 1.52, ground(FARM - 1.5, .1) + .22, .05); backrock.scale.set(.85, 1.35, 1.1); backrock.rotation.y = .6;
// the post, its lantern, the ropes
const PX = 1.15, PZ = .25, post = mk("post", wood, S); post.position.set(PX, ground(PX, PZ), PZ); post.scale.setScalar(1.12);
const lantern = new THREE.Group(); S.add(lantern);
{ const br = new THREE.MeshStandardMaterial({ color: 0xa8842c, metalness: .85, roughness: .35 }), gl = new THREE.MeshBasicMaterial({ color: 0xffc36b });
  const add = (g, m, y) => { const o = new THREE.Mesh(g, m); o.position.y = y; lantern.add(o); return o; };
  add(new THREE.CylinderGeometry(.062, .062, .15, 8), gl, 0); add(new THREE.CylinderGeometry(.085, .095, .025, 8), br, -.09); add(new THREE.ConeGeometry(.10, .09, 8), br, .12); const r = add(new THREE.TorusGeometry(.035, .008, 8, 20), br, .19);
  for (let i = 0; i < 8; i++) { const a = i / 8 * PI2, o = add(new THREE.CylinderGeometry(.006, .006, .17, 5), br, 0); o.position.x = .072 * Math.cos(a); o.position.z = .072 * Math.sin(a); } }
const glowTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(.25, "rgba(255,255,255,.35)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const spr = (c, o, s) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: c, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.scale.setScalar(s); S.add(m); return m; };
const halo = spr(0xffa040, .55, 1.7), seedGlow = spr(0xffd070, 0, 1.2);
const twist = canvasTex(64, (u, v) => .25 + .75 * Math.abs(Math.sin(Math.PI * (u * 1 + v * 1))), 1);
const ropeMat = new THREE.MeshStandardMaterial({ color: 0xe0bd84, roughness: .9, bumpMap: twist, bumpScale: 3, map: twist });
const mkRope = () => { const m = new THREE.Mesh(new THREE.BufferGeometry(), ropeMat); m.castShadow = true; m.frustumCulled = false; S.add(m); return m; };
const rope = mkRope(), loops = mkRope();
function setRope(m, pts, r = .02) { const c = new THREE.CatmullRomCurve3(pts), L = c.getLength(); m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(c, 90, r, 8); const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * L * 9, uv.getY(i)); }
const muzzle = () => camBody.localToWorld(V(1.86, 1.98, .02));
function hang(a, b, sag, n = 14) { const o = []; for (let i = 0; i <= n; i++) { const k = i / n, p = a.clone().lerp(b, k); p.y -= sag * 4 * k * (1 - k); p.y = Math.max(p.y, ground(p.x, p.z) + .03); o.push(p); } return o; }
function drag(dir, t, len = 2.2) { const a = muzzle(), o = [a], g = V(a.x - dir * .5, 0, a.z + .35); g.y = ground(g.x, g.z) + .03; o.push(V(a.x - dir * .12, a.y * .62, a.z + .12), V(a.x - dir * .30, a.y * .2, a.z + .25), g);
  for (let i = 1; i <= 9; i++) { const x = g.x - dir * len * i / 9, z = g.z + .16 * Math.sin(i * .95 + x * 1.1); o.push(V(x, ground(x, z) + .03, z)); } return o; }
function knot(k) { const o = [], n = 60, y0 = ground(PX, PZ) + .78; for (let i = 0; i <= n; i++) { const a = i / n * PI2 * 3.2, r = mix(.30, .108, k); o.push(V(PX - r * Math.cos(a), y0 + .055 * (i / n * 3.2) + (1 - k) * .1 * Math.sin(a * 1.3), PZ + r * Math.sin(a))); } return o; }

// rocks and dry grass; dust in the air; the rain; the plant
for (let i = 0; i < 46; i++) { const c = i % 2 ? FARM : 0, a = H(i, 3) * PI2, d = 3.4 + 9 * H(i, 5), x = c + d * Math.cos(a), z = -Math.abs(d * Math.sin(a)) * .9 + .6, r = mk("rock", stone, S); r.position.set(x, ground(x, z), z); r.scale.setScalar(.10 + .32 * H(i, 7) ** 3); r.rotation.y = 7 * H(i, 9); }
{ const g = new THREE.BufferGeometry(), v = []; for (let c = 0; c < 70; c++) { const s = c % 2 ? FARM : 0, x0 = s + (H(c, 1) - .5) * 15, z0 = -1.6 - 9 * H(c, 2); for (let b = 0; b < 16; b++) { const a = H(c, b) * PI2, h = .16 + .28 * H(b, c), x = x0 + .1 * Math.cos(a), z = z0 + .1 * Math.sin(a), y = ground(x, z), l = .5 * h;
      v.push(x - .008, y, z, x + .008, y, z, x + l * Math.cos(a), y + h, z + l * Math.sin(a)); } }
  g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x8c7a48, side: THREE.DoubleSide, roughness: 1 })); m.castShadow = true; S.add(m); }
const DN = 420, dustG = new THREE.BufferGeometry(); dustG.setAttribute("position", new THREE.BufferAttribute(new Float32Array(DN * 3), 3));
const dust = new THREE.Points(dustG, new THREE.PointsMaterial({ map: glowTex, color: 0xffd9a0, size: .055, transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false })); dust.frustumCulled = false; S.add(dust);
const RN = 1500, rainG = new THREE.BufferGeometry(); rainG.setAttribute("position", new THREE.BufferAttribute(new Float32Array(RN * 6), 3));
const rain = new THREE.LineSegments(rainG, new THREE.LineBasicMaterial({ color: 0xcdeaf0, transparent: true, opacity: .5, depthWrite: false })); rain.frustumCulled = false; S.add(rain);
const PLX = FARM + .25, PLZ = .5, palm = new THREE.Group(); palm.position.set(PLX, ground(PLX, PLZ), PLZ); S.add(palm);
const leafM = new THREE.MeshStandardMaterial({ color: 0x4f9a56, side: THREE.DoubleSide, roughness: 1, emissive: 0x0d3a1c, emissiveIntensity: .5 });
const fronds = []; { const st = new THREE.Mesh(new THREE.CylinderGeometry(.022, .045, .55, 10), new THREE.MeshStandardMaterial({ color: 0x6f7f3a, roughness: .8 })); st.position.y = .27; st.castShadow = true; palm.add(st);
  for (let i = 0; i < 13; i++) { const v = [], L = .62 + .25 * H(i, 2), n = 16; const P = k => V(L * k, .55 * Math.sin(k * 1.9) * (1 - .25 * k) * (1.25 - .07 * i), 0);
      for (let j = 0; j < n; j++) { const k = j / n, a = P(k), b = P(k + 1 / n), w = .17 * Math.sin(Math.PI * Math.pow(k * .92 + .06, .7)); for (const s of [1, -1]) v.push(a.x, a.y, 0, b.x, b.y, 0, b.x + .05, b.y - w * .35, s * w); v.push(a.x, a.y - .004, -.007, a.x, a.y - .004, .007, b.x, b.y, 0); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, leafM), h = new THREE.Group(); m.castShadow = true; h.add(m); h.position.y = .5; h.rotation.y = i * 2.4; palm.add(h); fronds.push(h); } }
const mound = new THREE.Mesh(new THREE.SphereGeometry(.3, 32, 16), mat(0x6b4426, "diffuseColor.rgb *= .45 + .9 * nn(vP * 26.);", { userData: { vert: "transformed *= 1. + .16 * sin(position.x * 23.) * sin(position.z * 19. + 1.) ;" } })); mound.scale.set(1.25, .26, 1); mound.position.set(PLX, ground(PLX, PLZ), PLZ); mound.receiveShadow = true; S.add(mound);

function look(p, q, fov) { cam.position.copy(p); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(q); }
const col = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);

function update(t) {
  let shot = "hook"; for (const [n, s] of TM.shots) if (t >= s) shot = n;                          // the order of the scenes comes from build.py
  const farm = shot === "plant" || shot === "idle", cx = farm ? FARM : 0;
  const day = shot === "sun" ? io(TM.sun0, 1.5, t) : shot === "plant" || shot === "end" ? 1 : 0, night = shot === "lock" || shot === "gap";
  // light
  skyU.uDay.value = day; skyU.uT.value = t; skyU.uSun.value.set(.10, mix(-.05, .125, io(TM.sun0, 3.2, t)), -1).normalize(); skyU.uMoonR.value = shot === "hook" ? .125 : .07;
  const md = shot === "hook" ? V(-.06, .10, -1) : night ? V(-.13, .27, -1) : farm ? V(.17, .30, -1) : V(-.16, .33, -1); skyU.uMoon.value.copy(md).normalize();
  const warm = shot === "plant" ? ss(TM.trust - .2, TM.trust + .9, t) : 0, dead = shot === "idle" ? 1 : 0;
  hemi.color.copy(col(0x6fa3a8, 0xffc890, day)); hemi.groundColor.copy(col(0x3a2a1c, 0x8a5a30, day)); hemi.intensity = mix(mix(.95, 1.25, dead), 1.35, day);
  key.color.copy(col(0xcfe9e2, 0xffb060, Math.max(day, warm * .5))); key.intensity = mix(2.7 - dead * .5, 3.6, day);
  key.position.set(cx - 3.2 + day * 5, mix(6.4, 4.4, day), -7.5); key.target.position.set(cx + .2, .4, .4);
  fill.position.set(cx + 4, 3.2, 8); fill.target.position.set(cx, 1, 0); fill.color.copy(col(0x8fc4c4, 0xffc890, Math.max(day, warm))); fill.intensity = mix(.62 + warm * .5, 1.35, day);
  S.fog.color.copy(col(0x17363c, 0xb5683a, day)); S.fog.density = mix(.0125, .011, day);
  // the lantern swings on the post
  const fl = 1 + .10 * Math.sin(t * 17) * Math.sin(t * 7.3) + .05 * Math.sin(t * 31), lx = PX + .16, ly = ground(PX, PZ) + .98;
  lantern.position.set(lx + .02 * Math.sin(t * 1.8), ly, PZ + .10); lantern.rotation.z = .1 * Math.sin(t * 1.8); lamp.position.copy(lantern.position).add(V(.10, .05, .42)); lamp.intensity = (shot === "tie" ? 3.6 : 6) * fl * (1 - .75 * day) * (farm ? 0 : 1); if (farm) { lamp.position.set(FARM + 1.5, 1.5, 2.4); lamp.intensity = dead ? 2.6 : 6 * (1 - .8 * day); }
  halo.position.copy(lantern.position).add(V(0, 0, .1)); halo.material.opacity = farm ? 0 : .55 * fl * (1 - .7 * day);
  // who is on set
  man.visible = shot === "ask" || shot === "wander" || shot === "sun" || shot === "end"; farmer.visible = shot === "plant" && t >= TM.trust; kneeler.visible = shot === "plant" && t < TM.trust; sleeper.visible = shot === "idle";
  backrock.visible = false; palm.visible = shot === "plant"; mound.visible = farm; camel.visible = shot !== "gap"; loops.visible = !farm; rope.visible = !farm; seedGlow.material.opacity = 0;
  camel.rotation.y = 0; camel.scale.setScalar(1);

  if (shot === "hook") {                                                                         // loose, and walking off
    const v = .55, x = -.95 + v * t; camel.position.set(x, ground(x, -1.2), -1.2); walk(1.1 + t * 3.6, 1); post.visible = lantern.visible = false; halo.material.opacity = 0; lamp.position.set(-2.2, 1.2, 1.6); lamp.intensity = 7;
    setRope(rope, drag(1, t, 2.6)); loops.visible = false; const k = io(0, TM.lock, t);
    const tx = x + mix(.42, .55, k); look(V(tx - .5 + .35 * k, mix(.70, .85, k), mix(9.6, 8.7, k)), V(tx, mix(2.62, 2.5, k), -1.2), 38);
  } else post.visible = lantern.visible = !farm;
  if (night) {                                                                         // the bare post; the camel far off
    const u = t - TM[shot], x = -4.6 - .5 * u; camel.position.set(x * .35 - .2, ground(x * .35, -13), -13 - u * .4); camel.rotation.y = 2.4; walk(t * 3.4, 1);
    setRope(loops, knot(.8)); const y = ground(PX - .5, PZ + .3) + .03, o = [V(PX - .11, ground(PX, PZ) + .80, PZ + .05), V(PX - .32, .38, PZ + .32), V(PX - .42, y, PZ + .42)]; for (let i = 1; i < 9; i++) { const xx = PX - .42 - .17 * i, zz = PZ + .45 + .22 * Math.sin(i * .9); o.push(V(xx, ground(xx, zz) + .03, zz)); } setRope(rope, o);
    const k = eo(TM[shot], 4.5, t); if (shot === "gap") look(V(mix(-.3, .15, k), .70, mix(6.4, 5.2, k)), V(mix(.35, .5, k), mix(1.75, 1.62, k), 0), 38); else look(V(mix(2.5, 1.2, k), .75, mix(4.4, 4.9, k)), V(mix(.75, .6, k), 1.12, 0), 38);
  }
  if (shot === "plant") {                                                                        // you do your part … then you trust
    const gr = back(TM.trust + .6, 1.1, t) * cl((t - TM.trust - .6) * 5), sprout = .16 * eo(TM.part + .45, .7, t); palm.scale.setScalar(Math.max(.001, sprout + gr * 1.02)); fronds.forEach((f, i) => { f.rotation.z = .05 * Math.sin(t * 2.2 + i) + (1 - cl(gr)) * .5; });
    kneeler.position.set(PLX - .82, ground(PLX - .82, PLZ), PLZ - .06); const w = Math.sin((t - TM.tk) * 7) * .5 + .5; kneeler.arms.forEach((a, i) => { a.rotation.z = -.32 + .24 * (i ? w : 1 - w); a.rotation.y = (i ? -1 : 1) * .22; }); kneeler.rotation.z = .02 * Math.sin((t - TM.tk) * 7);
    farmer.position.set(PLX - 1.12, ground(PLX - 1.15, PLZ - .3), PLZ - .3); farmer.rotation.y = -.42; const up = eo(TM.trust, .8, t); farmer.arms.forEach((a, i) => { a.rotation.z = mix(.1, 1.12, up); a.rotation.y = (i ? 1 : -1) * mix(.1, .02, up); });
    seedGlow.position.set(PLX, ground(PLX, PLZ) + .3, PLZ + .1); seedGlow.material.opacity = .6 * Math.exp(-4 * Math.abs(t - TM.part - .55)) + .45 * warm * (1 - .5 * cl(gr)) ; seedGlow.scale.setScalar(1.2 + warm);
    const k = io(TM.tk, TM.gap - TM.tk, t), k2 = io(TM.trust - .15, 1.3, t); look(V(FARM + mix(.75, -.45, k), mix(.72, .85, k2), mix(4.5, 6.3, k2)), V(FARM + mix(-.22, -.38, k2), mix(1.28, 1.86, k2), .2), 38);
  }
  if (shot === "idle") {                                                                         // nothing done, nothing grows
    sleeper.position.set(FARM - .78, ground(FARM - .78, .25) - .01, .25); sleeper.rotation.y = Math.PI - .22; sleeper.scale.set(1.18, 1.18 * (1 + .012 * Math.sin(t * 2.2)), 1.18); backrock.visible = true;
    const k = io(TM.tl, TM.end - TM.tl, t); look(V(FARM + mix(-.9, -.1, k), .95, mix(6.8, 6.2, k)), V(FARM - .60, 1.72, .2), 38);
  }
  if (["ask", "wander", "tie", "sun", "end"].includes(shot)) {
    camel.position.set(-1.55, ground(-1.2, -.35), -.45); walk(.6 + Math.sin(t * .8) * .12, .22); camBody.rotation.y = .03 * Math.sin(t * .9); camel.updateMatrixWorld(true);
    man.position.set(2.15, ground(2.15, .1), .05); man.rotation.y = Math.PI + .35;
  }
  camel.updateMatrixWorld(true); if (shot === "hook") setRope(rope, drag(1, t, 2.6));
  if (shot === "ask") {
    const g = eo(TM.q, .6, t), talk = .12 * Math.sin(t * 4.2); man.arms[0].rotation.set(0, .2, .15 + .5 * g + talk); man.arms[1].rotation.set(0, -.3, .35 * g - talk);
    setRope(rope, hang(muzzle(), man.arms[1].localToWorld(V(.36, -.46, 0)), .75)); loops.visible = false; man.updateMatrixWorld(true);
    const k = io(TM.q, TM.wander - TM.q, t); look(V(mix(1.5, .5, k), mix(1.1, .9, k), mix(9.2, 10.6, k)), V(mix(.70, .50, k), mix(2.0, 2.35, k), 0), 38);
  }
  if (shot === "wander") {                                                                       // the wrong answer: he lets go, and it walks off past us
    const u = t - TM.wander, x = -1.0 + .62 * u, k = eo(TM.wander, 3.2, t); camel.position.set(x, ground(x, .55), .55); camBody.rotation.y = 0; walk(1.1 + u * 4, 1); camel.updateMatrixWorld(true); setRope(rope, drag(1, t, 2.0)); loops.visible = false;
    man.position.set(-1.35, ground(-1.35, -1.5), -1.5); man.rotation.y = -.25; const sh = eo(TM.wander, .5, t); man.arms.forEach((a, i) => a.rotation.set(0, (i ? 1 : -1) * .75 * sh, .55 * sh + .05 * Math.sin(t * 3)));
    look(V(mix(.1, .75, k), .95, mix(8.4, 9.4, k)), V(mix(.1, .55, k), mix(2.05, 2.2, k), 0), 38);
  }
  if (shot === "tie") {                                                                          // the rope goes round the post and pulls tight
    const p = io(TM.ans + .1, .9, t), tg = back(TM.tight - .12, .4, t); setRope(loops, knot(cl(.35 + .35 * p + .3 * tg, 0, 1.03)), .021); setRope(rope, hang(muzzle(), knot(1)[0], mix(.55, .03, cl(tg, 0, 1)) + .02 * Math.exp(-6 * Math.max(0, t - TM.tight)) * Math.sin(t * 60)), .021);
    man.position.x = 1.95; man.arms.forEach((a, i) => a.rotation.set(0, (i ? -1 : 1) * .1, .55 - .3 * tg));
    const k = eo(TM.ans, 2.6, t); look(V(mix(2.35, 1.75, k), mix(1.35, 1.25, k), mix(3.5, 4.0, k)), V(PX - .22, mix(1.52, 1.80, k), .1), 38);
  }
  if (shot === "sun" || shot === "end") {
    setRope(loops, knot(1), .021); setRope(rope, hang(muzzle(), knot(1)[0], .05), .021); man.position.set(2.25, ground(2.25, .1), .05); man.rotation.y = Math.PI * .60; const up = eo(TM.sun0, .9, t); man.arms.forEach((a, i) => a.rotation.set(0, (i ? 1 : -1) * .06, mix(.3, 1.12, up)));
    const k = eo(TM.sun0, 3.4, t), dr = (t - (shot === "end" ? TM.end : TM.sun0)) * .02; look(V(mix(1.0, .55, k) - dr, mix(1.0, .85, k), mix(6.6, 10.9, k)), V(mix(.75, .45, k), mix(1.7, 2.5, k), 0), 38);
  }
  // the slams shake the camera
  for (const [s, a] of TM.shakes) if (t >= s && t < s + .5) { const e = a * Math.exp(-8 * (t - s)); cam.position.x += e * Math.sin((t - s) * 95); cam.position.y += e * Math.cos((t - s) * 78); }
  // dust and rain
  const dp = dustG.attributes.position; for (let i = 0; i < DN; i++) { const x = cam.position.x - 4.5 + ((H(i, 1) * 9 + t * (.15 + .25 * H(i, 4))) % 9), y = .05 + 4.6 * H(i, 2) + .12 * Math.sin(t * .8 + i), z = -4 + 9 * H(i, 3); dp.setXYZ(i, x, y, z); } dp.needsUpdate = true; dust.material.opacity = farm && t > TM.trust && shot === "plant" ? .2 : mix(.45, .5, day);
  const rn = shot === "plant" ? ss(TM.trust + .2, TM.trust + .7, t) * (1 - ss(TM.gap - .5, TM.gap, t)) : 0; rain.visible = rn > 0; rain.material.opacity = .42 * rn;
  if (rn) { const rp = rainG.attributes.position; for (let i = 0; i < RN; i++) { const x = FARM - 4 + 8 * H(i, 1), z = -4 + 8.5 * H(i, 3), y = 6 - ((H(i, 2) * 6 + t * (6.5 + 2 * H(i, 4))) % 6), l = .16 + .1 * H(i, 5); rp.setXYZ(i * 2, x, y, z); rp.setXYZ(i * 2 + 1, x + .015, y + l, z); } rp.needsUpdate = true; }
  R.render(S, cam);
}
window.update3d = update;
