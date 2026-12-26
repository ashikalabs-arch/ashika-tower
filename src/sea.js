// The moving water. The pictures are rendered with a sea that has no foam in it; this file draws the waves over them, live.
// For every picture it knows where the camera stood (sea/cams.json) and where water is seen (sea/<sequence>/<number>.png, white = water or the last metres of sand).
// From that it finds, for every point of the screen, the spot on the real sea in metres, and works out what the water does there:
//   the swell comes in towards the beach, rises, breaks at a different place each time, runs up the sand, and draws back;
//   between the waves the rendered water itself drifts, so nothing in the sea stands still.
// Units are metres and seconds, x east (the ocean), y north, z up, as in the 3D model.
import * as THREE from 'three'
import { makeBetween } from './between.js'

export const SPEED = 1.15   // 1 = a calm evening in real time

export const WATER = /* glsl */`
const float LINE = 134.6667;   // where the sand meets the water on the towers' own line (x), the same curve as in the 3D model
const float SEAZ = -2.;
const float K = .271, S0 = 9.;   // how fast a wave comes in over a beach this steep: it slows down and the waves close up as the water gets shallow
const float PERIOD = 8.5;
float shoreX(float y) { return 6. * sin(y / 170.) + 3. * sin(y / 61. + 1.) + LINE; }
float h1(float n) { return fract(sin(n * 91.345) * 47453.5453); }
float h2(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 43.7 + p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vn(p); p = mat2(.8, .6, -.6, .8) * p * 2.03 + 7.1; a *= .5; } return s / .9375; }
vec2 h22(vec2 p) { return vec2(h2(p), h2(p + 71.7)); }
float web(vec2 p) {   // the net that foam falls apart into: distance to the edges between bubbles, 0 on a thread
  vec2 i = floor(p), f = fract(p); float a = 9., b = 9.;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), r = g + h22(i + g) - f; float d = dot(r, r); if (d < a) { b = a; a = d; } else if (d < b) b = d; }
  return sqrt(b) - sqrt(a);
}
// what the surf does at a spot: x = foam, y = how much darker the water or the sand is, z = how much lighter (the back of a wave catching the sky)
vec3 surf(vec2 P, float t, float px) {
  float y = P.y, s = P.x - shoreX(y); if (s < -13. || s > 130.) return vec3(0);
  float sp = max(s, 0.), root = sqrt(sp + S0), ta = -(root - sqrt(S0)) / K, v = 2. * K * root;   // when a wave passes this spot, before it reaches the sand, and how fast it is going here
  float aw = max(.22, .7 * px / v), foam = 0., dark = 0., lite = 0.;
  float grain = fb(P * vec2(.55, .42)), blot = fb(P * vec2(.13, .075) + 3.), warp = fb(P * .21 + 40.); vec2 Q = P + vec2(warp, grain) * 5.; float net = min(web(Q * vec2(.24, .15)), web(Q * vec2(.52, .33) + 9.) * 1.5), far = smoothstep(3.5, 1.2, px);
  float n0 = floor(t / PERIOD);
  for (int i = -1; i <= 3; i++) {
    float id = n0 + float(i), r = h1(id), tau = t - id * PERIOD - (r - .5) * 2.4 - (vn(vec2(y / 70., id * 5.3)) - .5) * 5. - (vn(vec2(y / 17., id * 9.1)) - .5) * 1.2;   // no wave is on the beat, and none is straight
    float big = .55 + .45 * r, where = vn(vec2(y / 52. + id * 17.3, id * 3.1)), sb = mix(9., 34., where) * big;   // where along the beach, and how far out, this one breaks
    if (s >= 0.) {
      float age = tau - ta, br = 1. - smoothstep(sb - 5., sb + 4., s), on = smoothstep(-aw, aw, age); if (age < -4. || age > 13.) continue;
      float lip = on * exp(-max(age, 0.) / (1.1 + .6 * r)) * (.86 + .4 * grain);
      float old = clamp(age / 7., 0., 1.), th = mix(.75, .0, sqrt(old)), lace = mix(.9 - old * .8, (1. - smoothstep(th * .4, th + .20, net)) * smoothstep(old * .62 - .12, old * .62 + .16, blot + .12), far), trail = on * exp(-max(age, 0.) / 5.2) * lace;
      float gap = smoothstep(.16, .40, vn(vec2(y / 26. + id * 11.7, id * 7.7)) + .28 * smoothstep(12., 2., s)); foam = max(foam, br * gap * max(lip, trail * .8));   // gap: stretches of beach where this wave passes without breaking
      float open = (1. - smoothstep(50., 118., s)) * big, un = 1. - br * .8;
      dark += .17 * open * un * exp(-pow((age + .9) / 1.05, 2.)); lite += .13 * open * un * exp(-pow((age - .7) / 1.1, 2.));
    } else {
      float R = mix(3.2, 8.5, vn(vec2(y / 33., id * 2.7))) * (.7 + .3 * big), tr = 4., q = -s / R; if (tau < 0. || tau > 15.) continue;
      if (q < 1.) {
        float up = tr * (1. - sqrt(1. - q)), back = tr + 5.5 * sqrt(max(1. - q, 0.)), a = tau - up;   // the sheet of water arrives here, and later it has drawn back past here
        float in_ = smoothstep(-.25, .25, a), out_ = 1. - smoothstep(back - 1.2, back + .8, tau);
        float th = mix(.5, .0, clamp(a / 4., 0., 1.));
        foam = max(foam, in_ * exp(-max(a, 0.) / .9) * (.55 + .5 * grain) * out_); foam = max(foam, in_ * out_ * .5 * exp(-max(a, 0.) / 2.4) * mix(th, 1. - smoothstep(th * .4, th + .28, net), far));
        dark = max(dark, in_ * mix(.10, .30, out_) * exp(-max(tau - back, 0.) / 5.));
      }
      float edge = (s + R * (.96 + .06 * grain)) / max(.35, px * .6); foam = max(foam, .42 * exp(-edge * edge) * smoothstep(tr * .7, tr, tau) * exp(-max(tau - tr, 0.) / 4.5));   // the thin line it leaves at its highest
    }
  }
  float dim = 1. / (1. + px * px / 30.);   // far away a pixel holds foam and water together
  return vec3(clamp(foam, 0., 1.) * mix(.5, 1., dim), clamp(dark, 0., .45) * dim, clamp(lite, 0., .3) * dim);
}
const vec3 FOAM_LO = vec3(.54, .60, .73), FOAM_HI = vec3(.80, .83, .90);   // foam in this dusk light, measured in the rendered pictures
// where the rendered water is taken from for this spot, in two overlapping turns, so that it keeps moving one way without ever running out
vec2 drift(vec2 P, float t, float ph, float dist) {
  float east = step(0., P.x), k = clamp(dist / 420., .6, 7.);
  vec2 go = mix(vec2(.35, .2), vec2(-2.6, .35), east) * (ph - .5) * k, wob = (vec2(vn(P / (3.4 * k) + vec2(t * .55, 0.)), vn(P / (3.4 * k) + vec2(17., -t * .5))) - .5) * 1.5 * k;
  return P - go + wob;
}
`

const VERT = /* glsl */`varying vec2 vUv; void main() { vUv = vec2(uv.x, 1. - uv.y); gl_Position = vec4(position.xy, 0., 1.); }`
const FRAG = /* glsl */`
precision highp float; varying vec2 vUv;
uniform sampler2D mA, mB, base; uniform float mixB, baseOn, t, lens, all, bent; uniform vec3 eye, zoom; uniform mat3 R;
${WATER}
vec2 screen(vec3 W) { vec3 c = (W - eye) * R; return vec2(.5 + c.x / -c.z * lens / 36., .5 - c.y / -c.z * lens / 22.5); }
float mask(vec2 u) { return bent > .5 ? texture2D(mA, u).a : mix(texture2D(mA, u).r, texture2D(mB, u).r, mixB); }
void main() {
  vec2 u = (vUv + (zoom.x - 1.) * zoom.yz) / zoom.x; float m = mask(u); if (m < .02) { gl_FragColor = vec4(0); return; }
  vec3 d = R * normalize(vec3((u.x - .5) * 36. / lens, (.5 - u.y) * 22.5 / lens, -1.)); if (d.z > -.0012) { gl_FragColor = vec4(0); return; }
  float far = (SEAZ - eye.z) / d.z; vec2 P = eye.xy + d.xy * far; float px = far * 36. / lens / 1500. / max(sqrt(-d.z), .05);
  vec3 c = vec3(0); float a = 0.;
  if (baseOn > .001) {
    float off = vn(P / 55.), p1 = fract(t / 3.6 + off), p2 = fract(p1 + .5);
    vec2 u1 = screen(vec3(drift(P, t, p1, far), SEAZ)), u2 = screen(vec3(drift(P, t, p2, far), SEAZ)); u1 = mix(u, u1, smoothstep(.85, 1., mask(u1))); u2 = mix(u, u2, smoothstep(.85, 1., mask(u2)));
    float s = P.x - shoreX(P.y), calm = P.x > 0. ? smoothstep(-1., 7., s) : 1.;   // the sand stays where it is
    u1 = mix(u, u1, calm); u2 = mix(u, u2, calm); c = mix(texture2D(base, u2).rgb, texture2D(base, u1).rgb, 1. - abs(2. * p1 - 1.)); a = baseOn;
  }
  vec3 f = P.x > 0. ? surf(P, t, px) : vec3(0); float haze = exp(-far / 5200.); f *= haze;
  c *= a; c *= 1. - f.y; a += (1. - a) * f.y; vec3 sky = vec3(.60, .62, .76); c = c * (1. - f.z) + sky * f.z; a += (1. - a) * f.z;
  vec3 fc = mix(FOAM_LO, FOAM_HI, clamp(f.x * 1.1, 0., 1.)); c = c * (1. - f.x) + fc * f.x; a += (1. - a) * f.x;
  gl_FragColor = vec4(c, a) * m * all;
}`

// what goes on the screen: the waves alone, clear everywhere else, or, between two pictures, the worked-out picture with the waves on it
const LAST = /* glsl */`varying vec2 vUv; uniform sampler2D waves, pic; uniform float bent; void main() { vec4 w = texture2D(waves, vec2(vUv.x, 1. - vUv.y)); gl_FragColor = bent > .5 ? vec4(texture2D(pic, vUv).rgb * (1. - w.a) + w.rgb, 1.) : w; }`

// the all-round picture of a room on its ball, with the sea outside the windows moving
const BALLV = /* glsl */`varying vec3 dir; void main() { dir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`
const BALLF = /* glsl */`
precision highp float; varying vec3 dir; uniform sampler2D map, col, sea; uniform float t, opacity, yc; uniform vec3 eye;
${WATER}
vec3 pic(vec2 u) { vec3 a = texture2D(map, u).rgb; if (yc < .5) return a; vec2 c = texture2D(col, u).rg - .50196; return vec3(a.r + 1.402 * c.y, a.r - .344136 * c.x - .714136 * c.y, a.r + 1.772 * c.x); }   // yc: the picture is kept as brightness (map) and colour (col)
vec2 at(vec3 d) { return vec2(.5 - atan(d.y, d.x) / 6.2831853, .5 - asin(clamp(d.z, -1., 1.)) / 3.14159265); }
void main() {
  vec3 d = normalize(vec3(dir.x, -dir.z, dir.y)); vec2 u = at(d); vec3 c = pic(u); float m = d.z < -.0012 ? texture2D(sea, u).r : 0.;
  if (m > .02) {
    float far = (SEAZ - eye.z) / d.z, px = far * 6.2831853 / 5000. / max(sqrt(-d.z), .05); vec2 P = eye.xy + d.xy * far; float off = vn(P / 55.), p1 = fract(t / 3.6 + off), p2 = fract(p1 + .5);
    vec2 u1 = at(normalize(vec3(drift(P, t, p1, far) - eye.xy, SEAZ - eye.z))), u2 = at(normalize(vec3(drift(P, t, p2, far) - eye.xy, SEAZ - eye.z))); u1 = mix(u, u1, smoothstep(.85, 1., texture2D(sea, u1).r)); u2 = mix(u, u2, smoothstep(.85, 1., texture2D(sea, u2).r));
    float s = P.x - shoreX(P.y), calm = P.x > 0. ? smoothstep(-1., 7., s) : 1.; vec3 w = mix(pic(mix(u, u2, calm)), pic(mix(u, u1, calm)), 1. - abs(2. * p1 - 1.));
    vec3 f = (P.x > 0. ? surf(P, t, px) : vec3(0)) * exp(-far / 5200.); w = mix(w * (1. - f.y), vec3(.60, .62, .76), f.z); w = mix(w, mix(FOAM_LO, FOAM_HI, clamp(f.x * 1.1, 0., 1.)) * .94, f.x); c = mix(c, w, m);
  }
  gl_FragColor = vec4(c, opacity);
}`
export const ballMaterial = () => { const none = blank(); return new THREE.ShaderMaterial({ uniforms: { map: { value: none }, col: { value: none }, yc: { value: 0 }, sea: { value: none }, none: { value: none }, t: { value: 0 }, opacity: { value: 0 }, eye: { value: new THREE.Vector3() } }, vertexShader: BALLV, fragmentShader: BALLF, side: THREE.BackSide, transparent: true }) }

const blank = () => { const t = new THREE.DataTexture(new Uint8Array([0]), 1, 1, THREE.RedFormat); t.needsUpdate = true; return t }
export function makeSea(canvas, cams) {
  const gl = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false, powerPreference: 'high-performance' }); gl.setClearColor(0, 0); gl.outputColorSpace = THREE.LinearSRGBColorSpace
  const scene = new THREE.Scene(), cam = new THREE.Camera(), none = blank(), masks = {}
  const baseTex = new THREE.Texture(); baseTex.flipY = false; baseTex.generateMipmaps = false; baseTex.minFilter = THREE.LinearFilter
  const U = { mA: { value: none }, mB: { value: none }, base: { value: none }, mixB: { value: 0 }, baseOn: { value: 0 }, t: { value: 0 }, lens: { value: 35 }, all: { value: 1 }, bent: { value: 0 }, eye: { value: new THREE.Vector3() }, zoom: { value: new THREE.Vector3(1, .5, .5) }, R: { value: new THREE.Matrix3() } }
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG, depthTest: false, depthWrite: false, transparent: true, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); quad.frustumCulled = false; scene.add(quad)
  const waves = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, minFilter: THREE.LinearFilter, generateMipmaps: false }), V = { waves: { value: waves.texture }, pic: { value: none }, bent: U.bent }, last = new THREE.Scene()   // the waves are worked out at 1920 wide at most, the picture under them at the full size of the screen
  const plate = new THREE.Mesh(quad.geometry, new THREE.ShaderMaterial({ uniforms: V, vertexShader: VERT, fragmentShader: LAST, depthTest: false, depthWrite: false, blending: THREE.NoBlending })); plate.frustumCulled = false; last.add(plate)
  const get = (s, i) => {   // the water mask of one picture; mostly it comes with the picture (between.js), and only the first ones are fetched here
    const k = `${s}/${String(i).padStart(3, '0')}`; if (masks[k]) return masks[k].ok ? masks[k].tex : null
    const im = new Image(), e = masks[k] = { ok: false }; im.onload = () => { const x = new THREE.Texture(im); x.format = THREE.RedFormat; x.flipY = false; x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; x.needsUpdate = true; e.tex = x; e.ok = true }; im.src = `/sea/${k}.png`; return null
  }
  const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), m4 = new THREE.Matrix4()
  const bt = makeBetween(gl, cams, get, (s, i, tex) => { const k = `${s}/${String(i).padStart(3, '0')}`; const old = masks[k]; if (old?.tex && old.tex !== tex) old.tex.dispose(); if (tex) masks[k] = { ok: true, tex }; else delete masks[k] })
  let now = null, pic = null, still = 0, loaded = null, empty = true, frame = -1
  return {
    // the picture on screen: its sequence, its number (12.4 = between two), how it is enlarged, and the picture itself, whose water is set moving once it rests
    show(s, i, im, z = 1, zx = .5, zy = .5) { const k = `${s}|${i}`; if (!now || now.k !== k) still = performance.now(); now = cams[s] ? { k, s, i, z, zx, zy } : null; pic = im },
    hide() { now = null },
    // the picture at place i of a sequence, also between two rendered ones, drawn here and not on the page behind; false while its pictures are not ready. dir: which way the turn goes
    fetchAll: s => bt.fetchAll(s).then(ok => { if (!ok) cams[s].forEach((_, i) => get(s, i)); return ok }), drop: bt.drop, near: (s, i, dir, loop) => bt.want(s, i, dir, loop, 99), reach: bt.reach, state: bt.state,   // near: get the pictures around place i ready; reach: how far there are pictures to go
    turnTo(s, i, { dir = 1, loop = true, speed = 0 } = {}) { bt.want(s, i, dir, loop, speed); if (!bt.draw(s, i, loop)) return false; const k = `${s}|${i}`; if (!now || now.k !== k) still = performance.now(); now = { k, s, i, z: 1, zx: .5, zy: .5, bent: true, dir, loop }; pic = null; return true },
    get bent() { return !!(now && now.bent) }, get sharp() { return !!(now && now.bent && bt.sharp(now.s)) }, get coming() { return !!(now && now.bent && bt.coming(now.s)) },
    size(w, h, ratio) { gl.setPixelRatio(1); const k = Math.min(1, 1920 / (w * ratio)); gl.setSize(Math.round(w * ratio), Math.round(h * ratio), false); waves.setSize(Math.round(w * ratio * k), Math.round(h * ratio * k)); bt.size(Math.round(w * ratio), Math.round(h * ratio)) },
    // once a frame, straight after the picture under it was drawn, so that waves and picture never part
    draw(again) {
      const fr = document.timeline.currentTime, ms = performance.now(); if (again && fr === frame) return; frame = fr; bt.warm()
      if (!now) { if (!empty) { gl.clear(); empty = true } return }
      if (now.bent && ms - still > 100 && !bt.sharp(now.s)) bt.want(now.s, now.i, now.dir, now.loop, 0)   // held still: the sharper pictures of this place
      const L = cams[now.s], n = L.length, i0 = Math.floor(now.i) % n, f = now.i - Math.floor(now.i), i1 = f ? (i0 + 1) % n : i0, a = get(now.s, i0), b = f ? get(now.s, i1) : a; if (!a) { if (!empty) { gl.clear(); empty = true } return }
      const A = L[i0], B = L[i1]; q1.set(A[4], A[5], A[6], A[3]); q2.set(B[4], B[5], B[6], B[3]); q1.slerp(q2, f); U.R.value.setFromMatrix4(m4.makeRotationFromQuaternion(q1)); U.eye.value.set(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, A[2] + (B[2] - A[2]) * f); U.lens.value = A[7] + (B[7] - A[7]) * f
      U.bent.value = now.bent ? 1 : 0; if (now.bent) V.pic.value = bt.picture; U.mA.value = now.bent ? bt.picture : a; U.mB.value = b || a; U.mixB.value = f; U.zoom.value.set(now.z, now.zx, now.zy); U.t.value = ms / 1000 * SPEED + 400
      const rest = ms - still
      if (rest > 140 && !f && pic && pic.complete && pic.naturalWidth) { if (loaded !== pic) { if (loaded && loaded.naturalWidth !== pic.naturalWidth) baseTex.dispose(); baseTex.image = pic; baseTex.needsUpdate = true; loaded = pic; U.base.value = baseTex } U.baseOn.value = Math.min(1, (rest - 140) / 700) } else U.baseOn.value = 0
      gl.setRenderTarget(waves); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(null); gl.render(last, cam); empty = false
    },
  }
}
