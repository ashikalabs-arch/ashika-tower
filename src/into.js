// Stepping into a room, and back out: one flight with no cut, from the open apartment seen from above down to where a person stands.
// The picture from above and the all-round picture of the room are both given their real depth (public/depth/plan and public/depth/pano, made in Blender), so both can be looked at from any place on the way.
// High up the first one is on the screen, near the floor the second; in between one turns into the other while every wall and sofa stays where it is.
import * as THREE from 'three'

// lb: the lobby, entered from the picture of the towers seen from the road
export const STRIP = { ph: .08, pn: .08, rs: .001, lb: .08 }, FAR = { ph: 14, pn: 14, rs: 20, lb: 1.3 }, STEEP = { ph: 1.2, pn: 1.2, rs: 1.2, lb: .14 }   // how steeply the camera comes down, in radians; how much of the edge goes on past the picture from above; at what distance the room's own picture begins to come in
export const DOOR = [340, 250, 185, 137, 101, 75, 55, 40, 30, 22, 16, 11.5, 8, 5.4, 3.6, 2.4, 1.3]   // how far from its end, in metres, there is a picture of its own on the way into the lobby
const PW = 960, PH = 600, RW = 1024, RH = 512   // the size of the distance maps: from above, all round
const TOPNEAR = { ph: 50, pn: 50, rs: 28, lb: 120 }, ROOMNEAR = .5   // the distance in metres that the maps call 1 (NEAR in building/film.py)
const RGB = /* glsl */`vec3 rgb(float y, vec2 c) { c -= .50196; return vec3(y + 1.402 * c.y, y - .344136 * c.x - .714136 * c.y, y + 1.772 * c.x); }`
const FROM = /* glsl */`uniform sampler2D dep; uniform vec3 eyeS, eyeT, tanT; uniform mat3 RS, RT; uniform float lensS, near; out vec2 vU; out float vIz, vH, vEdge; float edge(vec2 d) { return mod(floor(d.g * 255. + .5), 2.); }
void put(vec3 dir, float iz) { vIz = iz; vH = eyeS.z + dir.z / max(iz, 1e-5); vec3 t = ((eyeS - eyeT) * iz + dir) * RT; float w = -t.z; gl_Position = vec4(t.x / tanT.x, t.y / tanT.y, w - .06 * iz, w); }`
const VPLAN = /* glsl */`${FROM}
void main() { vU = position.xy; vec2 d = texelFetch(dep, ivec2(clamp(vU, 0., .9999) * vec2(${PW}., ${PH}.)), 0).rg; vEdge = edge(d); float iz = (d.r * 65280. + d.g * 255.) / 65535. / near;
  put(RS * vec3((vU.x - .5) * 36. / lensS, (.5 - vU.y) * 22.5 / lensS, -1.), iz); }`
const VROOM = /* glsl */`${FROM}
void main() { vU = position.xy; ivec2 k = ivec2(int(mod(floor(vU.x * ${RW}.), ${RW}.)), int(clamp(vU.y * ${RH}., 0., ${RH - 1}.))); vec2 d = texelFetch(dep, k, 0).rg; vEdge = edge(d); float iz = (d.r * 65280. + d.g * 255.) / 65535. / near;
  float a = (.5 - vU.x) * 6.2831853, e = (.5 - vU.y) * 3.14159265; put(vec3(cos(e) * cos(a), cos(e) * sin(a), sin(e)), iz); }`
const FPART = /* glsl */`
precision highp float; uniform sampler2D colY, colC; uniform float cut, weak, inner, high, low, strip; uniform vec2 cells; uniform vec3 eyeT; in vec2 vU; in float vIz, vH, vEdge; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; ${RGB}
void main() {   // inner: only the side of things that faces the standing point is known, so seen from outside a wall or a ceiling is left out. weak: how much a stretch between a near thing and a far one counts
  if (inner > .5 && (!gl_FrontFacing || (vH > high && eyeT.z > vH))) discard;   // and so is what hangs from the ceiling, until the camera is below it
  vec2 over = max(abs(vU - .5) - .5, 0.), m = vU, st = vec2(vU.x > .5 ? .001 : strip, strip); bool past = inner < .5 && over.x + over.y > 0.; if (past) m = mix(vU, .5 + sign(vU - .5) * (.5 - st + abs(mod(over, 2. * st) - st)), step(1e-9, over));   // past the edge of the picture from above, its outermost strip goes on; at the right only its last line, which is the sea, or the way from the bridge to the lifts
  vec2 dx = dFdx(vU), dy = dFdy(vU); float ix = dFdx(vIz), iy = dFdy(vIz), det = dx.x * dy.y - dx.y * dy.x; det = abs(det) < 1e-14 ? 1e-14 : det;
  float g = length(vec2(ix * dy.y - iy * dx.y, iy * dx.x - ix * dy.x) / det / cells) / max(vIz, low);
  o0 = vec4(rgb(textureLod(colY, m, 0.).r, textureLod(colC, m, 0.).rg), 1.); o1 = vec4(vIz * gl_FragCoord.w, g < cut ? mix(1., weak, smoothstep(0., .55, vEdge)) : weak, 0., 1.); if (past) o1.g = .05;
}`
const FJOIN = /* glsl */`
precision highp float; uniform sampler2D a0, a1, b0, b1, colY, colC; uniform float t, last, lone; uniform vec3 tanT; uniform mat3 RT; in vec2 vU; layout(location = 0) out vec4 o0; ${RGB}
void main() {
  vec3 A = texture(a0, vU).rgb, B = texture(b0, vU).rgb; float p = texture(a1, vU).g, q = texture(b1, vU).g, wa = p * max(1. - t, .5 * (1. - q)) * last, wb = t * q, wc = lone * t * t * (1. - q) * (1. - p);   // what the room's picture does not see, such as the floor behind a sofa, is known from above
  vec3 d = normalize(RT * vec3((vU.x * 2. - 1.) * tanT.x, (vU.y * 2. - 1.) * tanT.y, -1.)), c = vec3(0); vec2 u = vec2(.5 - atan(d.y, d.x) / 6.2831853, .5 - asin(clamp(d.z, -1., 1.)) / 3.14159265);
  if (wc > 0.) c = rgb(textureLod(colY, u, 0.).r, textureLod(colC, u, 0.).rg);   // where neither knows anything: the room as it looks from its standing point
  o0 = vec4((A * wa + B * wb + c * wc) / max(wa + wb + wc, 1e-5), 1.);
}`
const FLAT = /* glsl */`out vec2 vU; void main() { vU = uv; gl_Position = vec4(position.xy, 0., 1.); }`

function grid(w, h, round) {   // one point for every point of a map; round: closed all the way round, and at the top and the bottom
  const W = round ? w + 1 : w, H = round ? h + 2 : h, p = new Float32Array(W * H * 3), ix = new Uint32Array((W - 1) * (H - 1) * 6), g = new THREE.BufferGeometry(); let n = 0
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = (j * W + i) * 3; p[k] = (i + .5) / w; p[k + 1] = round ? Math.min(1, Math.max(0, (j - .5) / h)) : (j + .5) / h; if (!round) { if (!i) p[k] = -.5; if (i === W - 1) p[k] = 1.5; if (!j) p[k + 1] = -.5; if (j === H - 1) p[k + 1] = 1.5 } }   // the outermost points reach well past the picture
  for (let i0 = 0; i0 < W - 1; i0 += 12) for (let j = 0; j < H - 1; j++) for (let i = i0; i < Math.min(i0 + 12, W - 1); i++) { const a = j * W + i, b = a + 1, c = a + W, d = c + 1; ix[n++] = a; ix[n++] = c; ix[n++] = b; ix[n++] = b; ix[n++] = c; ix[n++] = d }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g
}
const tex = (data, w, h, format, filter = THREE.LinearFilter) => { const t = new THREE.DataTexture(data, w, h, format); t.minFilter = t.magFilter = filter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; return t }
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }, mix = (a, b, k) => a + (b - a) * k

const facing = (yaw, pitch) => { const c = Math.cos(pitch), f = new THREE.Vector3(c * Math.cos(yaw), c * Math.sin(yaw), Math.sin(pitch)), r = new THREE.Vector3(Math.sin(yaw), -Math.cos(yaw), 0), u = new THREE.Vector3().crossVectors(r, f); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(r, u, f.clone().negate())) }   // a level head looking this way, in Blender's axes
// the way: k = 0 above the open apartment, k = 1 standing in the room. The camera comes down from behind the place where one will stand, looking at it, and lifts its eyes on the last metres
export function way(cam0, steep, at, yaw, pitch, tan) {
  const [x, y, z, w, a, b, c, lens] = cam0, C0 = new THREE.Vector3(x, y, z), E = new THREE.Vector3(...at), Q0 = new THREE.Quaternion(a, b, c, w), Qm = facing(yaw, -steep), Q1 = facing(yaw, pitch); if (Q0.dot(Qm) < 0) Q0.set(-Q0.x, -Q0.y, -Q0.z, -Q0.w); if (Qm.dot(Q1) < 0) Q1.set(-Q1.x, -Q1.y, -Q1.z, -Q1.w)
  const off = C0.clone().sub(E), r0 = off.length(), d0 = off.clone().normalize(), d1 = new THREE.Vector3(0, 0, 1).applyQuaternion(Qm), arc = new THREE.Quaternion().setFromUnitVectors(d0, d1), none = new THREE.Quaternion(), LOW = .012
  return { r0, turn: 2 * Math.acos(Math.min(1, Math.abs(Q0.dot(Qm)))), at(k, eye, q) {
    const s = ease((k - .14) / .6), up = ease((k - .46) / .54), e = ease(k), r = r0 * (LOW ** e - LOW) / (1 - LOW); eye.copy(d0).applyQuaternion(none.clone().slerp(arc, s)).multiplyScalar(r).add(E); q.copy(Q0).slerp(Qm, s).slerp(Q1, up); return { r, tan: mix(18 / lens, tan, ease((k - .25) / .75)) }
  } }
}

export function doorCams(w) {   // the cameras of the pictures on the way into the lobby: places of the way itself
  const eye = new THREE.Vector3(), q = new THREE.Quaternion(), find = r => { let a = 0, b = 1; for (let i = 0; i < 50; i++) { const m = (a + b) / 2; if (w.at(m, eye, q).r > r) a = m; else b = m } return a }
  return DOOR.map(r => { const { tan } = w.at(find(r), eye, q); return [eye.x, eye.y, eye.z, q.w, q.x, q.y, q.z, 18 / tan] })
}

export function makeInto(gl) {
  // ---------- pictures: unpacked by a helper away from the page, and handed to the graphics chip one strip a frame, so that nothing on the screen waits for them ----------
  let id = 0, hurry = false; const crew = [], jobs = new Map(), queue = [], later = []   // two helpers: one for what is needed now, one for the rooms that may be asked for next; hurry: one of those has been asked for
  const ask = (msg, onstrip, spare = 0) => new Promise((yes, no) => { let helper = crew[spare]; if (!helper) { helper = crew[spare] = new Worker(new URL('./unpack.js', import.meta.url), { type: 'module' }); helper.onmessage = ({ data }) => { const j = jobs.get(data.id); if (data.strip) return j.onstrip(data.strip); jobs.delete(data.id); data.bad ? j.no(new Error(data.bad)) : j.yes(data.o) }; helper.onerror = e => { for (const j of jobs.values()) j.no(e); jobs.clear() } } const k = ++id; jobs.set(k, { yes, no, onstrip }); helper.postMessage({ id: k, ...msg }) })
  const blob = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.blob() })
  const cx = gl.getContext(), wipe = cx.createFramebuffer()
  function empty(w, h, format) {   // blanked by the graphics chip: left to itself, Safari does it when the first strip comes, and takes 90 thousandths of a second
    const t = tex(null, w, h, format); t.source.dataReady = false; gl.initTexture(t); gl.state.bindFramebuffer(cx.FRAMEBUFFER, wipe); gl.state.buffers.color.setMask(true)
    const at = x => cx.framebufferTexture2D(cx.FRAMEBUFFER, cx.COLOR_ATTACHMENT0, cx.TEXTURE_2D, x, 0); at(gl.properties.get(t).__webglTexture); cx.clear(cx.COLOR_BUFFER_BIT); at(null); gl.state.bindFramebuffer(cx.FRAMEBUFFER, null); return t
  }
  async function picture(url, high = 512, spare = 0) {   // -> { y, c }: brightness at full size, colour at half size
    const b = await blob(url), o = {}; let n = 0, sent = 0, all = null; const done = new Promise(r => { all = r })
    const { w, h } = await ask({ pic: b, strips: high }, s => { n++; (spare ? later : queue).push(() => { if (!o.y) { o.y = empty(s.w, s.h, THREE.RedFormat); o.c = empty(s.w / 2, s.h / 2, THREE.RGFormat) } const a = tex(s.y, s.w, s.rows, THREE.RedFormat), c = tex(s.c, s.w / 2, s.rows / 2, THREE.RGFormat); gl.copyTextureToTexture(a, o.y, null, new THREE.Vector2(0, s.row)); gl.copyTextureToTexture(c, o.c, null, new THREE.Vector2(0, s.row / 2)); if (++sent * high >= s.h) all() }) }, spare)
    await done; return o
  }
  async function depth(url, w, h, spare = 0) { const o = await ask({ map: await blob(url) }, null, spare); return tex(o, w, h, THREE.RGFormat, THREE.NearestFilter) }
  async function mask(url, spare = 0) { const { w, h, m } = await ask({ mask: await blob(url) }, null, spare); return new Promise(r => (spare ? later : queue).push(() => { const t = tex(m, w, h, THREE.RedFormat); gl.initTexture(t); r(t) })) }   // where the sea is outside a room's windows
  const drop = o => { if (o) for (const k of ['y', 'c', 'd', 'm']) o[k]?.dispose() }
  const plans = {}, rooms = new Map()   // the open apartments stay, and the rooms of the last one
  const both = (p, d) => Promise.all([p, depth(d, PW, PH)]).then(([p, d]) => ({ ...p, d })), n3 = i => String(i).padStart(3, '0')
  const plan = k => plans[k] ??= k !== 'lb' ? both(picture(`/plan/${k}.jpg`), `/depth/plan/${k}.png`) : Promise.all([both(picture('/film/ring_rest/060.jpg'), '/depth/ring/060.png'), ...DOOR.map((_, i) => both(picture(`/film/door/${n3(i)}.jpg`, 1200), `/depth/door/${n3(i)}.png`))])   // the lobby has a row of pictures on its way
  const forget = k => { const o = plans[k]; delete plans[k]; o?.then(l => [l].flat().forEach(drop), () => {}) }
  const homeOf = k => k.split('_')[0]
  function room(k, spare = 0, flat = false) {   // -> { y, c, d, m }: the picture, its distances, and where the sea is outside its windows. spare: it is not asked for yet. flat: a home of your own, which needs no map of distances because no camera flies into it
    let r = rooms.get(k); if (r) { if (!spare && !r.o) { hurry = true; r.got.finally(() => { hurry = false }).catch(() => {}) } return r.got }
    r = { o: null }; r.got = Promise.all([picture(`/pano/${k}.jpg`, 512, spare), flat ? null : depth(`/depth/pano/${k}.png`, RW, RH, spare), k.startsWith('lb') ? null : mask(`/sea/pano/${k}.png`, spare).catch(() => null)]).then(([p, d, m]) => r.o = { ...p, d, m }); r.got.catch(() => rooms.delete(k)); rooms.set(k, r)
    for (const [q, v] of rooms) if (homeOf(q) !== homeOf(k) && v !== busy) { rooms.delete(q); v.got.then(drop, () => {}) }
    return r.got
  }
  let busy = null   // the room on the screen is never let go

  // ---------- drawing one place of the way ----------
  const cam = new THREE.Camera(), lay = o => { o.frustumCulled = false; const s = new THREE.Scene(); s.add(o); return s }, m3 = () => ({ value: new THREE.Matrix3() }), v3 = () => ({ value: new THREE.Vector3() })
  const T = { eyeT: v3(), RT: m3(), tanT: v3() }, part = (cells, more) => ({ ...T, dep: { value: null }, colY: { value: null }, colC: { value: null }, eyeS: v3(), RS: m3(), lensS: { value: 35 }, near: { value: 1 }, cells: { value: new THREE.Vector2(...cells) }, ...more })
  const above = () => part([PW, PH], { cut: { value: .0045 }, weak: { value: .4 }, inner: { value: 0 }, high: { value: 1e6 }, low: { value: 1e-6 }, strip: { value: .08 } }), UP = above(), UQ = above(), UR = part([RW, RH], { cut: { value: .05 }, weak: { value: .02 }, inner: { value: 1 }, high: { value: 0 }, low: { value: .1 }, strip: { value: 1 } }), UJ = { ...T, a0: { value: null }, a1: { value: null }, b0: { value: null }, b1: { value: null }, colY: UR.colY, colC: UR.colC, t: { value: 0 }, last: { value: 1 }, lone: { value: 0 } }
  const mat = (uniforms, vertexShader, fragmentShader, more) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader, fragmentShader, side: THREE.DoubleSide, blending: THREE.NoBlending, ...more })
  let sPlan = null, sNext = null, sRoom = null, A = null, B = null; const sJoin = lay(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat(UJ, FLAT, FJOIN, { depthTest: false, depthWrite: false })))
  const target = (w, h) => { const t = new THREE.WebGLRenderTarget(w, h, { count: 2, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }), d = t.textures[1]; d.type = THREE.HalfFloatType; d.format = THREE.RGFormat; d.minFilter = d.magFilter = THREE.NearestFilter; return t }
  const make = () => { sPlan ??= lay(new THREE.Mesh(grid(PW, PH), mat(UP, VPLAN, FPART))); sNext ??= lay(new THREE.Mesh(sPlan.children[0].geometry, mat(UQ, VPLAN, FPART))) }, make2 = () => { sRoom ??= lay(new THREE.Mesh(grid(RW, RH, true), mat(UR, VROOM, FPART))) }
  let warmed = false; const first = (s, t) => () => { gl.setRenderTarget(t()); gl.render(s(), cam); gl.setRenderTarget(null) }
  function warm() { if (warmed) return; warmed = true; queue.push(make, make2, ready, first(() => sPlan, () => A), first(() => sRoom, () => B), first(() => sJoin, () => A)) }   // everything the first flight needs, made one piece a frame while the open apartment stands still
  function ready() {
    const s = gl.getDrawingBufferSize(new THREE.Vector2()); make(); make2()
    if (!A || A.width !== s.x || A.height !== s.y) { A?.dispose(); B?.dispose(); A = target(s.x, s.y); B = target(s.x, s.y) }
  }
  const m4 = new THREE.Matrix4(), axes = (q, R) => R.setFromMatrix4(m4.makeRotationFromQuaternion(q))
  const eye = new THREE.Vector3(), quat = new THREE.Quaternion(); let now = null
  const load = (U, o, [x, y, z, w, a, b, c, lens], near) => { U.eyeS.value.set(x, y, z); axes(new THREE.Quaternion(a, b, c, w), U.RS.value); U.lensS.value = lens; U.near.value = near; U.dep.value = o.d; U.colY.value = o.y; U.colC.value = o.c }
  return {
    forget, plan, room, mask, warm, get busy() { return !!queue.length }, idle: () => !queue.length && !later.length,
    pump(free = true) { const f = queue.shift() || (free || hurry ? later.shift() : null); f && f(); if (hurry && later.length) later.shift()() },   // called every frame: one strip; free: nothing is flying, so the rooms that may be asked for next can come too
    hold(k) { busy = rooms.get(k) || null },
    // topK: which picture it starts from, and cam0 its camera; at, yaw, pitch, tan: where one stands, which way one looks, half the width of what is seen
    start({ topK, cam0, planO, roomO, at, yaw, pitch, tan }) {
      ready(); const lb = topK === 'lb'; now = { way: way(cam0, STEEP[topK], at, yaw, pitch, tan), from: FAR[topK], to: lb ? .5 : 3, row: null }; for (const U of [UP, UQ]) { U.strip.value = STRIP[topK]; U.cut.value = lb ? .02 : .0045; U.weak.value = lb ? .1 : .4; U.low.value = lb ? .004 : 1e-6 }
      if (lb) now.row = [cam0, ...doorCams(now.way)].map((cam, i) => ({ o: planO[i], cam, near: i ? i < 7 ? 12 : 2 : TOPNEAR.lb, r: i ? DOOR[i - 1] : 1e9 })); else load(UP, planO, cam0, TOPNEAR[topK])
      UR.eyeS.value.set(...at); UR.near.value = ROOMNEAR; UR.high.value = lb ? 1e6 : at[2] + .9; this.give(roomO); return now.way.turn
    },
    give(roomO) { now.room = roomO; if (roomO) { UR.dep.value = roomO.d; UR.colY.value = roomO.y; UR.colC.value = roomO.c } },   // the room's picture may come while the camera is already on its way
    // draws place k. Returns how far the camera still is from the standing point, in metres
    draw(k) {
      const { r, tan } = now.way.at(k, eye, quat); T.eyeT.value.copy(eye); axes(quat, T.RT.value); T.tanT.value.set(tan, tan / 1.6, 0); let t = now.room ? 1 - ease((r - now.to) / (now.from - now.to)) : 0, s = sRoom; const last = ease((r - .04) / .5), R = now.row
      if (R) { let i = 0; while (i < R.length - 1 && r <= R[i + 1].r) i++; load(UP, R[i].o, R[i].cam, R[i].near); if (i < R.length - 1) { const n = R[i + 1], a = Math.log(i ? R[i].r : now.way.r0); load(UQ, n.o, n.cam, n.near); s = sNext; t = ease((a - Math.log(r)) / (a - Math.log(n.r))) } }   // between two pictures of the row
      UJ.t.value = t; UJ.last.value = last; UJ.lone.value = s !== sRoom ? 0 : .02 + .4 * (1 - ease((r - .3) / 1.4)); UR.weak.value = 1 - .98 * last   // on the last half metre the room's picture takes over whole
      gl.setClearColor(0, 0); gl.setRenderTarget(A); gl.clear(); if (last > 0) gl.render(sPlan, cam); gl.setRenderTarget(B); gl.clear(); if (t > 0) gl.render(s, cam)
      UJ.a0.value = A.textures[0]; UJ.a1.value = A.textures[1]; UJ.b0.value = B.textures[0]; UJ.b1.value = B.textures[1]; gl.setRenderTarget(null); gl.render(sJoin, cam); return r
    },
    needs: k => now.way.at(k, eye, quat).r < now.from + .5,   // from here on the room's picture is needed
  }
}
