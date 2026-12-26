// The angles between two pictures. The turn is rendered every three degrees; laying one picture over the next in between showed everything twice, which looks soft and moves in jumps.
// Here both neighbours are bent into the exact angle instead. For every point of a picture a map (public/depth, made in Blender) says how far away it is, so its place from a slightly
// different camera is known: far things slide a long way, the towers hardly move. What one picture cannot see because a tower hides it, the picture on the other side fills in,
// and what both miss, such as the city between the palms of the sky pool, comes from the next picture out on either side.
import * as THREE from 'three'

const W = 960, H = 600, UNIT = 120   // the size of the distance maps; nearness is counted as UNIT metres divided by the distance
// ring: the whole turn waits on the graphics chip, because a hand can turn it faster than pictures can be unpacked. Of the others only the pictures around the camera wait there: `keep` of them, `ahead` of them on the side it is going to.
// near: the distance in metres that the maps call 1 (NEAR in building/film.py); the flights come close to things. fine: there are sharper pictures of it (film/<sequence>_rest). The way back is quick, so more of a flight is held.
const PLAN = { ring: { all: true, near: 120, fine: true }, arrive: { near: 120, fine: true, keep: 18, ahead: 9 }, rise_rs: { near: 12, keep: 46, ahead: 40 }, rise_ph: { near: 12, keep: 28, ahead: 27 }, fly_ph: { near: 12, keep: 26, ahead: 20 } }
const BEHIND = 3, WORKERS = 3, WAIT = 6   // pictures held behind the camera; helpers that unpack pictures (unpack.js), and how many unpacked ones may wait to go to the graphics chip
const SLOW = 14, SHARP = 6, COMES = .25   // below this many pictures a second the sharper pictures (film/<sequence>_rest) take part; how many of those are held; seconds for one to come in, so that nothing jumps
const VERT = /* glsl */`
uniform sampler2D dep; uniform vec3 eyeS, eyeT; uniform mat3 RS, RT; uniform float lensS, lensT, near, skirt; out vec2 vU; out float vIz, vRim, vOut;
void main() {
  vU = position.xy; vec2 d = texelFetch(dep, ivec2(vU * vec2(${W}., ${H}.)), 0).rg; float low = floor(d.g * 255. + .5), iz; vRim = mod(low, 8.); iz = (d.r * 65280. + low - vRim) / 65535. / near; vIz = iz;
  vec2 o = step(1. - 1. / vec2(${W}., ${H}.), vU) - step(vU, 1. / vec2(${W}., ${H}.)), r = vU + o * skirt; vOut = skirt > 0. ? max(abs(o.x), abs(o.y)) : 0.;   // the outermost points are pulled out past the edge, so that a camera that turns never sees an empty corner
  vec3 t = ((eyeS - eyeT) * iz + RS * vec3((r.x - .5) * 36. / lensS, (.5 - r.y) * 22.5 / lensS, -1.)) * RT; float w = -t.z;
  gl_Position = vec4(t.x * lensT / 18., -t.y * lensT / 11.25, w * .9999 - 1.6667 * near * iz, w);
}`
const FRAG = /* glsl */`
precision highp float; uniform sampler2D colY, colC, finY, finC, mask; uniform float k, cut, slim; in vec2 vU; in float vIz, vRim, vOut; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
vec3 rgb(float y, vec2 c) { c -= .50196; return vec3(y + 1.402 * c.y, y - .344136 * c.x - .714136 * c.y, y + 1.772 * c.x); }   // a picture is kept as brightness and colour, like a JPEG
void main() {   // q: how far this point can be trusted: the skin stretched from the edge of a near thing to what lies far behind it is not a real surface
  vec2 dx = dFdx(vU), dy = dFdy(vU); float ix = dFdx(vIz), iy = dFdy(vIz), det = dx.x * dy.y - dx.y * dy.x; det = abs(det) < 1e-14 ? 1e-14 : det;
  float g = length(vec2(ix * dy.y - iy * dx.y, iy * dx.x - ix * dy.x) / det / vec2(${W}., ${H}.)) * ${UNIT}., q = vOut > .03 ? .1 : g < cut ? (vRim > .5 ? .7 : 1.) : length(vec2(ix, iy)) * ${UNIT}. > g * slim ? .3 : .1;   // .3: still about as narrow as it was in the picture, so nothing is missing under it. .7: the widened rim of a near thing (depth_maps.py), in the colours of what was behind it
  vec3 c = rgb(texture(colY, vU).r, texture(colC, vU).rg); if (k > 0.) c = mix(c, rgb(texture(finY, vU).r, texture(finC, vU).rg), k); o0 = vec4(c, texture(mask, vU).r); o1 = vec4(vIz * gl_FragCoord.w * ${UNIT}., q, 0., 1.); gl_FragDepth = q > .5 ? gl_FragCoord.z : .99999;   // such a skin only shows where there is nothing else at all
}`
const JOIN = /* glsl */`
precision highp float; uniform sampler2D a0, a1, b0, b1, c0, c1, d0, d1; uniform float f, far; in vec2 vU; layout(location = 0) out vec4 o0;
void main() {   // where the two disagree about what stands here, the nearer thing is in front
  vec4 a = texture(a0, vU), b = texture(b0, vU); vec2 p = texture(a1, vU).rg, q = texture(b1, vU).rg; float k = smoothstep(.15, .85, f);
  float wa = 1. - k, wb = k;
  if (p.g > .5 && q.g > .5 && (p.g > .9) != (q.g > .9)) { float t = p.g < .9 ? smoothstep(0., .12, f) : smoothstep(0., .12, 1. - f); if (p.g < .9) { wa *= 1. - t; wb = max(wb, t); } else { wb *= 1. - t; wa = max(wa, t); } }   // a rim gives way to the picture that sees the place itself
  else if (p.g > .5 && q.g > .5) { wa *= 1. - smoothstep(.006 * far, .014 * far, q.r - p.r) * smoothstep(0., .12, f); wb *= 1. - smoothstep(.006 * far, .014 * far, p.r - q.r) * smoothstep(0., .12, 1. - f); if (wa + wb < 1e-4) { wa = step(q.r, p.r); wb = 1. - wa; } }
  else if (p.g > .5) wb = 0., wa = 1.; else if (q.g > .5) wa = 0., wb = 1.; else if (max(p.g, q.g) > .2) { wa *= step(.2, p.g); wb *= step(.2, q.g); if (wa + wb < 1e-4) { wa = step(.2, p.g); wb = 1. - wa; } } else {   // seen by neither
    vec2 r = texture(c1, vU).rg, s = texture(d1, vU).rg; float wc = step(.5, r.g), wd = step(.5, s.g); if (wc + wd > 1.5) { wc = step(r.r, s.r); wd = 1. - wc; }
    if (wc + wd > .5) { o0 = texture(c0, vU) * wc + texture(d0, vU) * wd; return; }
    if (q.g < .05) wb = 0., wa = 1.; else if (p.g < .05) wa = 0., wb = 1.;
  }
  o0 = (a * wa + b * wb) / (wa + wb);
}`
const FLAT = /* glsl */`out vec2 vU; void main() { vU = uv; gl_Position = vec4(position.xy, 0., 1.); }`

const grid = step => {   // one point for every point of the distance map, or for every second one; the triangles go down in narrow bands, which the graphics chip gets through faster than long rows
  const w = W / step, h = H / step, p = new Float32Array(w * h * 3), ix = new Uint32Array((w - 1) * (h - 1) * 6), g = new THREE.BufferGeometry(); let n = 0
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = (j * w + i) * 3; p[k] = (i * step + .5) / W; p[k + 1] = (j * step + .5) / H }
  for (let i0 = 0; i0 < w - 1; i0 += 12) for (let j = 0; j < h - 1; j++) for (let i = i0; i < Math.min(i0 + 12, w - 1); i++) { const a = j * w + i, b = a + 1, c = a + w, d = c + 1; ix[n++] = a; ix[n++] = c; ix[n++] = b; ix[n++] = b; ix[n++] = c; ix[n++] = d }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g
}
const texture = (data, w, h, format, filter = THREE.LinearFilter) => { const t = new THREE.DataTexture(data, w, h, format); t.minFilter = t.magFilter = filter; t.needsUpdate = true; return t }

export function makeBetween(gl, cams, maskOf, giveMask) {
  const cam = new THREE.Camera(), lay = o => { o.frustumCulled = false; const s = new THREE.Scene(); s.add(o); return s }
  const U = { dep: { value: null }, colY: { value: null }, colC: { value: null }, finY: { value: null }, finC: { value: null }, k: { value: 0 }, cut: { value: .01 }, slim: { value: 1e9 }, skirt: { value: 0 }, mask: { value: null }, eyeS: { value: new THREE.Vector3() }, eyeT: { value: new THREE.Vector3() }, RS: { value: new THREE.Matrix3() }, RT: { value: new THREE.Matrix3() }, lensS: { value: 35 }, lensT: { value: 35 }, near: { value: 120 } }
  const J = { a0: { value: null }, a1: { value: null }, b0: { value: null }, b1: { value: null }, c0: { value: null }, c1: { value: null }, d0: { value: null }, d1: { value: null }, f: { value: 0 }, far: { value: 1 } }
  const bending = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: U, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, blending: THREE.NoBlending }), bend = lay(new THREE.Mesh(grid(1), bending)), rough = lay(new THREE.Mesh(grid(2), bending))   // rough: for the two outer pictures, which only fill gaps
  const join = lay(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: J, vertexShader: FLAT, fragmentShader: JOIN, depthTest: false, depthWrite: false, blending: THREE.NoBlending })))
  let A = null, B = null, A2 = null, B2 = null, C = null   // the two neighbours and the two beyond them, bent into the angle, and the finished picture
  const sets = {}, m4 = new THREE.Matrix4(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), name = i => String(i).padStart(3, '0')
  const camera = (L, a, eye, R) => {   // where the camera stands at place a of a sequence, also between two pictures
    const n = L.length, i = Math.floor(a), f = a - i, P = L[i % n], Q = L[(i + 1) % n]; q1.set(P[4], P[5], P[6], P[3]); if (f) { q2.set(Q[4], Q[5], Q[6], Q[3]); q1.slerp(q2, f) }
    R.setFromMatrix4(m4.makeRotationFromQuaternion(q1)); const k = f ? 1 : 0; eye.set(P[0] + (Q[0] - P[0]) * f * k, P[1] + (Q[1] - P[1]) * f * k, P[2] + (Q[2] - P[2]) * f * k); return P[7] + (Q[7] - P[7]) * f * k
  }
  let crew = null, jobs = new Map(), next = 0, active = null   // the helpers, what they are working on, and the sequence the camera is in
  function start() {
    crew = Array.from({ length: WORKERS }, () => { const w = new Worker(new URL('./unpack.js', import.meta.url), { type: 'module' }); w.free = true; w.onmessage = ({ data }) => { const j = jobs.get(data.id); jobs.delete(data.id); w.free = true; j.done(data.bad ? null : data.o); pump() }; w.onerror = () => { for (const e of Object.values(sets)) e.off = true }; return w })
  }
  function fetchAll(s) {   // the packed pictures wait in memory; the helpers unpack them
    if (sets[s]) return sets[s].got
    const n = cams[s].length, e = sets[s] = { s, n, ...PLAN[s], noSharp: !PLAN[s].fine, at: 0, files: [], ready: new Map(), busy: new Set(), queue: [], hi: new Map(), hiBusy: new Set(), hiQueue: [], spare: [], on: new Map() }, blob = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.blob() })
    try { if (!crew) start() } catch { e.off = true; return e.got = Promise.resolve(false) }
    return e.got = Promise.all(cams[s].map(async (_, i) => { e.files[i] = await Promise.all([blob(`/film/${s}/${name(i)}.jpg`), blob(`/depth/${s}/${name(i)}.png`), blob(`/sea/${s}/${name(i)}.png`)]) })).then(() => { e.in = true; pump(); return true }, () => { e.off = true; return false })
  }
  const away = (e, v, a, loop) => { const d = Math.abs(v - a); return loop ? Math.min(d, e.n - d) : d }
  const give = (msg, done) => { const w = crew.find(w => w.free); w.free = false; const id = ++next; jobs.set(id, { done }); w.postMessage({ id, ...msg }) }
  function unpack(e, i) {
    e.busy.add(i); const [pic, dep, sea] = e.files[i]
    give({ pic, dep, sea }, o => { e.busy.delete(i); if (!o) { e.off = true; return } e.ready.set(i, { raw: o, up: false }); if (e.all) e.files[i] = null })
  }
  function unpackSharp(e, i) {
    e.hiBusy.add(i); const bad = () => { e.hiBusy.delete(i); e.noSharp = true }
    fetch(`/film/${e.s}_rest/${name(i)}.jpg`).then(r => { if (!r.ok) throw 0; return r.blob() }).then(pic => { e.hiFiles ??= new Map(); e.hiFiles.set(i, pic); pump() }).catch(bad)
  }
  // what the helpers do next: first the pictures the camera is about to pass, then the sharper ones for it, then the rest of a sequence that is held as a whole, nearest first
  function pump() {
    if (!crew) return; const E = Object.values(sets).filter(e => !e.off).sort((a, b) => (b === active) - (a === active)); let waiting = E.reduce((n, e) => n + e.busy.size + [...e.ready.values()].filter(p => !p.up).length, 0)
    for (const e of E) while (e.queue.length && crew.some(w => w.free)) { const i = e.queue.shift(); if (e.files[i] && !e.ready.has(i) && !e.busy.has(i)) { unpack(e, i); waiting++ } }
    for (const e of E) { while (!e.noSharp && e.hiQueue.length && e.hiBusy.size < 2) { const i = e.hiQueue.shift(); if (!e.hi.has(i) && !e.hiBusy.has(i)) unpackSharp(e, i) }
      if (e.hiFiles) for (const [i, pic] of e.hiFiles) { if (!crew.some(w => w.free)) break; e.hiFiles.delete(i); give({ pic }, o => { e.hiBusy.delete(i); if (o) e.hi.set(i, { raw: o, up: false, t0: 0 }); else e.noSharp = true }) } }
    for (const e of E) if (e.all && e.in && e.ready.size + e.busy.size < e.n) while (waiting < WAIT && crew.some(w => w.free)) { let b = -1; for (let i = 0; i < e.n; i++) if (!e.ready.has(i) && !e.busy.has(i) && (b < 0 || away(e, i, e.at, true) < away(e, b, e.at, true))) b = i; if (b < 0) break; unpack(e, b); waiting++ }
  }
  const toChip = (...T) => { for (const t of T) { gl.initTexture(t); t.image.data = null } }   // once it is on the graphics chip the page need not hold it any more
  function upload(e, i, p) {
    if (p.up) return; const { w, h, y, c, d, dw, dh, m, mw, mh } = p.raw; p.y = texture(y, w, h, THREE.RedFormat); p.c = texture(c, w / 2, h / 2, THREE.RGFormat); p.dep = texture(d, dw, dh, THREE.RGFormat, THREE.NearestFilter); const mask = texture(m, mw, mh, THREE.RedFormat)
    toChip(p.y, p.c, p.dep, mask); giveMask(e.s, i, mask); p.raw = null; p.up = true
  }
  function uploadSharp(e, h) {   // the sharper ones take turns in the same few places
    const { w, h: H, y, c } = h.raw; h.t = e.spare.pop(); if (h.t) { h.t[0].image.data = y; h.t[1].image.data = c; h.t[0].needsUpdate = h.t[1].needsUpdate = true } else h.t = [texture(y, w, H, THREE.RedFormat), texture(c, w / 2, H / 2, THREE.RGFormat)]
    toChip(...h.t); h.raw = null; h.up = true
  }
  function want(s, a, dir = 1, loop = true, speed = 0) {   // keep the pictures around place a ready, more of them on the side the turn is going to
    const e = sets[s]; if (!e || e.off) return; active = e; e.at = a; const i = Math.floor(a), L = [i, i + 1], step = dir < 0 ? -1 : 1, from = dir < 0 ? i : i + 1, wrap = v => loop ? ((v % e.n) + e.n) % e.n : v
    for (let k = 1; k <= (e.ahead || 9); k++) { L.push(from + k * step); if (k <= BEHIND) L.push((dir < 0 ? i + 1 : i) - k * step) }
    e.queue = L.map(wrap).filter(v => v >= 0 && v < e.n && !e.ready.has(v) && !e.busy.has(v))
    e.hiQueue = speed < SLOW ? (a === i ? [i, i + step] : [i, i + 1, from + step, from + 2 * step]).map(wrap).filter(v => v >= 0 && v < e.n && !e.hi.has(v) && !e.hiBusy.has(v)) : []; pump()
    const far = (M, n) => M.size > n ? [...M.keys()].sort((x, y) => away(e, y, a, loop) - away(e, x, a, loop)).slice(0, M.size - n) : []
    for (const v of far(e.hi, SHARP)) { const h = e.hi.get(v); if (h.t) e.spare.push(h.t); e.hi.delete(v) }
    if (!e.all) for (const v of far(e.ready, e.keep)) letGo(e, v)
  }
  function letGo(e, i) { const p = e.ready.get(i); if (p.up) { for (const t of [p.y, p.c, p.dep]) t.dispose(); if (!e.fine) giveMask(e.s, i, null) } e.ready.delete(i) }
  const apart = new THREE.Vector3()
  function draw1(s, i, target, main) {
    const e = sets[s], p = e.ready.get(i), h = main && e.hi.get(i), k = h && h.up ? Math.min(1, (performance.now() - (h.t0 ||= performance.now())) / 1000 / COMES) : 0; if (main) e.on.set(i, k)
    upload(e, i, p); U.colY.value = p.y; U.colC.value = p.c; U.finY.value = k ? h.t[0] : p.y; U.finC.value = k ? h.t[1] : p.c; U.k.value = k; U.dep.value = p.dep; U.mask.value = maskOf(s, i); U.lensS.value = camera(cams[s], i, U.eyeS.value, U.RS.value); U.near.value = e.near; U.skirt.value = e.fine ? 0 : .1; U.slim.value = e.fine ? 1e9 : .5 * W / target.width; U.cut.value = (main ? .01 : .005) * J.far.value; gl.setRenderTarget(target); gl.clear(); gl.render(main ? bend : rough, cam) }
  return {
    fetchAll, want, camera,
    get picture() { return C && C.texture },   // the finished picture, first row at the top; its fourth channel says where water is
    size(w, h) {
      for (const t of [A, B, A2, B2, C]) t && t.dispose()
      const two = (k = 1) => { const t = new THREE.WebGLRenderTarget(Math.round(w * k), Math.round(h * k), { count: 2, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), d = t.textures[1]; d.type = THREE.HalfFloatType; d.format = THREE.RGFormat; d.minFilter = d.magFilter = THREE.NearestFilter; return t }
      A = two(); B = two(); A2 = two(.5); B2 = two(.5); C = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false })
      const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true   // everything is drawn once with nothing in it, so that the first turn does not wait for the graphics chip to get ready
      for (const k of ['colY', 'colC', 'finY', 'finC', 'dep', 'mask']) U[k].value = t; for (const r of [A, B, A2, B2]) { gl.setRenderTarget(r); gl.clear(); gl.render(bend, cam); gl.render(rough, cam) }
      J.a0.value = A.textures[0]; J.a1.value = A.textures[1]; J.b0.value = B.textures[0]; J.b1.value = B.textures[1]; J.c0.value = A2.textures[0]; J.c1.value = A2.textures[1]; J.d0.value = B2.textures[0]; J.d1.value = B2.textures[1]; gl.setRenderTarget(C); gl.render(join, cam); gl.setRenderTarget(null)
    },
    warm() {   // unpacked pictures go to the graphics chip ahead of their turn, one or two a frame
      const t0 = performance.now(), E = Object.values(sets); let any = false; for (const e of E) for (const h of e.hi.values()) if (!h.up) { uploadSharp(e, h); pump(); return }
      for (const e of E) for (const [i, p] of e.ready) if (!p.up) { if (any && performance.now() - t0 > 1) { pump(); return } upload(e, i, p); any = true }
      if (any) pump()
    },
    // how far the camera may go from place a towards place b: only as far as there are pictures for it, so it slows down for a moment and never shows a broken one
    reach(s, a, b, loop = true) {
      const e = sets[s]; if (!e) return a; if (e.off) return b; const has = v => e.ready.has(loop ? ((v % e.n) + e.n) % e.n : v); if (has(Math.floor(b)) && has(Math.ceil(b))) return b
      want(s, b, Math.sign(b - a) || 1, loop, 99); let at = a; if (b > a) for (let v = Math.ceil(a); v <= b && has(v); v++) at = Math.max(at, v); else for (let v = Math.floor(a); v >= b && has(v); v--) at = Math.min(at, v); return at
    },
    drop(s) { const e = sets[s]; if (!e || e.all) return; e.queue = []; for (const i of [...e.ready.keys()]) letGo(e, i) },   // not needed for now
    state: s => { const e = sets[s]; return e ? { ready: e.ready.size, up: [...e.ready.values()].filter(p => p.up).length, sharp: e.hi.size, off: !!e.off } : null },
    sharp: s => { const e = sets[s]; return !!e && e.on.size > 0 && [...e.on.values()].every(k => k >= 1) },   // the picture on screen is made of the sharper ones only
    coming: s => { const e = sets[s]; return !!e && [...e.on].some(([i, k]) => k < 1 && e.hi.get(i)?.up) },   // a sharper one is on its way in, so the same place has to be drawn again
    // draws place a of sequence s into `picture`; false when the pictures for it are not there yet
    draw(s, a, loop = true) {
      const e = sets[s]; if (!e || e.off || !A) return false
      const i = Math.floor(a), l = i, h = Math.ceil(a), has = v => { const k = loop ? ((v % e.n) + e.n) % e.n : v; return e.ready.has(k) ? k : -1 }, lo = has(l), hi = has(h); if (lo < 0 || hi < 0) return false   // only ever from the two pictures right beside this place
      let lo2 = has(l - 1), hi2 = has(h + 1); if (lo2 < 0) lo2 = lo; if (hi2 < 0) hi2 = hi
      const P = cams[s][lo], Q0 = cams[s][hi === lo ? hi2 : hi]; J.far.value = e.fine ? 1 : Math.min(12, 25 / Math.max(.1, apart.set(P[0] - Q0[0], P[1] - Q0[1], P[2] - Q0[2]).length()))   // the shorter the way between two pictures, the less a wrong distance shows; the turn, 25 metres a picture, is the measure
      U.lensT.value = camera(cams[s], a, U.eyeT.value, U.RT.value); gl.setClearColor(0, 0); e.on.clear()
      draw1(s, lo, A, true); const one = lo === hi; if (!one) draw1(s, hi, B, true); const Q = one ? A : B; if (!one) { draw1(s, lo2, A2); draw1(s, hi2, B2) }
      J.a0.value = A.textures[0]; J.a1.value = A.textures[1]; J.b0.value = Q.textures[0]; J.b1.value = Q.textures[1]; J.c0.value = A2.textures[0]; J.c1.value = A2.textures[1]; J.d0.value = B2.textures[0]; J.d1.value = B2.textures[1]; J.f.value = one ? 0 : Math.min(1, Math.max(0, (a - l) / (h - l)))
      gl.setRenderTarget(C); gl.render(join, cam); gl.setRenderTarget(null); return true
    },
  }
}
