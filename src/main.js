// Tower site. Every picture is rendered in Blender; this page only plays them. One screen, no scrolling.
// 1. The page opens on the first picture of the arrival: the towers and the shore from the south-east, with the headline. Scrolling moves the camera round until it faces the towers from the ocean.
// 2. From there it is an interface: dragging or scrolling turns the building, all the way round and either way, through a ring of pictures (scrolling never goes back to the opening; the logo does), every apartment lights under the mouse, one home at a time.
//    Its card carries a small plan of the floor: where the home is, where the lifts are, and which door is its own.
// 3. The penthouse and the bridge residence can be entered, both the same way. The ring turns to the front, the flight goes up to the apartment,
//    the camera rises above it and what covers it goes away. The penthouse: up to the tower top, above it, and the roof fades. The bridge residence: straight up and over
//    both towers like a crane, down between them to the sky pool, and the pool fades away. The apartment lies open,
//    seen from above, with a numbered point on every room. A point opens its room: an all-round picture seen from one fixed standing point,
//    looked round by dragging, not walked. The camera flies down into it without a cut (into.js).
// 4. The lobby is entered from the road: the ring turns to the bay side and the camera flies in through the front doors.
// 5. Your own homes, listed in ../my-homes.json: any other home in the towers can be opened too, with a soft fade into its rooms. How to add one: docs/ADD-A-HOME.md
import * as THREE from 'three'
import './style.css'
import { makeSea, ballMaterial, SPEED } from './sea.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { logo } from './name.js'
import { makeInto } from './into.js'
import { homeplan, layoutOf } from './homeplan.js'
import MINE from '../my-homes.json'

const $ = s => document.querySelector(s)
const [M, PAN, PLP, PLN, PLB, CAMS] = await Promise.all(['/film/meta.json', '/pano/panos.json', '/plan/ph.json', '/plan/pn.json', '/plan/rs.json', '/sea/cams.json'].map(u => fetch(u).then(r => r.json())))
const PL = { PH: PLP, PN: PLN, BR: PLB }   // for each apartment that opens from above: its points, its captions, and where its flight hands over to the rise
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x) }
const wait = ms => new Promise(r => setTimeout(r, ms)), next = () => new Promise(requestAnimationFrame)

// ---------- pictures ----------
const sea = makeSea($('#sea'), CAMS)   // the waves, drawn live over whichever picture is on screen
const seq = (dir, n) => { const s = { dir, n, im: [], got: [] }; s.load = () => { if (!s.im.length) for (let i = 0; i < n; i++) { const im = new Image(); s.got[i] = new Promise(r => { im.onload = im.onerror = r }); im.src = `/film/${dir}/${String(i).padStart(3, '0')}.jpg`; im.sea = [dir, i]; s.im[i] = im } return Promise.all(s.got) }; return s }
const ARR = seq('arrive', M.NA), RING = seq('ring', M.NR), FLY = { PH: seq('fly_ph', PL.PH.F0 + 1) }, RISE = { PH: seq('rise_ph', PL.PH.NRISE), BR: seq('rise_rs', PL.BR.NRISE) }
RISE.PN = RISE.PH   // the two penthouses share the way up; from above, the one being looked at is lit and the other has its lights down
const TOP = { PH: new Image(), PN: new Image(), BR: new Image() }, TOPSRC = { PH: '/plan/ph.jpg', PN: '/plan/pn.jpg', BR: '/plan/rs.jpg' }, topReady = {}   // each apartment from above with its cover left out; loaded after the building pictures
TOP.PH.sea = ['top', 0]; TOP.PN.sea = ['top', 1]; TOP.BR.sea = ['top', 2]   // the water seen from above
for (const k in TOP) topReady[k] = new Promise(r => { TOP[k].onload = TOP[k].onerror = r })
const DECK = Object.assign(new Image(), { sea: ['rise_rs', PL.BR.NRISE - 1] }), deckReady = new Promise(r => { DECK.onload = DECK.onerror = r })   // the sky pool from above, the picture that fades
const needTop = id => { if (!TOP[id].src) TOP[id].src = TOPSRC[id]; if (id === 'BR' && !DECK.src) DECK.src = '/plan/rs_deck.jpg'; return id === 'BR' ? Promise.all([topReady.BR, deckReady]) : topReady[id] }
const stage = $('#stage'), ctx = stage.getContext('2d')
let rect = { x: 0, y: 0, w: 1, h: 1 }, shown = null
function draw(im, z = 1, zx = .5, zy = .5) { if (!im || !im.complete || !im.naturalWidth) return; shown = im; if (ctx.globalAlpha === 1) im.sea ? sea.show(...im.sea, im, z, zx, zy) : sea.hide(); ctx.drawImage(im, rect.x - (z - 1) * zx * rect.w, rect.y - (z - 1) * zy * rect.h, rect.w * z, rect.h * z) }   // z: enlarged about the point zx, zy of the picture
async function dissolve(a, b, ms) { const t0 = performance.now(); for (;;) { const k = clamp((performance.now() - t0) / ms); draw(a); ctx.globalAlpha = ease(k); draw(b); ctx.globalAlpha = 1; if (k >= 1) draw(b); sea.draw(); if (k >= 1) break; await next() } }

// ---------- the overlay that lights apartments: unseen copies of every apartment, seen through the same camera as the picture ----------
const gl = new THREE.WebGLRenderer({ canvas: $('#gl'), alpha: true, antialias: true }); gl.setClearColor(0, 0)
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(2 * Math.atan(M.sensor / 2 / M.lens / 1.6) * 180 / Math.PI, 1.6, 1, 5000)
const B2T = (x, y, z) => new THREE.Vector3(x, z, -y)   // Blender is z-up, three.js is y-up
const hide = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide })
const glow = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: .8, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthFunc: THREE.LessEqualDepth, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })
const lit = new THREE.Mesh(new THREE.BufferGeometry(), glow); lit.visible = false; lit.renderOrder = 2; scene.add(lit)
const rim = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xfff4e0, transparent: true, opacity: .95 })); rim.renderOrder = 3; lit.add(rim)   // a fine bright line round the home that is lit
const homes = []
function curtain(pts, z0, z1, lid) {   // a band standing on a line of points; with a lid it is a closed shape that the mouse finds from any side
  const v = [], ix = []; pts.forEach(([x, y], i) => { v.push(...B2T(x, y, z0).toArray(), ...B2T(x, y, z1).toArray()); if (i) { const a = (i - 1) * 2; ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3) } })
  if (lid) { const c = v.length / 3, m = pts.reduce((s, p) => [s[0] + p[0] / pts.length, s[1] + p[1] / pts.length], [0, 0]); v.push(...B2T(m[0], m[1], z1).toArray()); for (let i = 1; i < pts.length; i++) ix.push((i - 1) * 2 + 1, i * 2 + 1, c) }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); return g
}
function home(geo, data) { const m = new THREE.Mesh(geo, hide); m.userData = data; scene.add(m); homes.push(m); return m }
// The homes. A floor's glass line is a loop of points, 0 at the ocean tip, running north; each home is a stretch of it. The numbers come from the 3D model, so the light falls on the real walls between homes.
const N = M.E.length, shared = new Set([0, M.FG, M.FG + 1, M.FB + 3]), at = (L, i) => L[((i % N) + N) % N]
const VIEW = { N: { '01': 'Ocean and park', '02': 'Ocean and garden court', '03': 'Park', '04': 'Garden court', '05': 'Bay, sunset and park', '06': 'Bay and sunset' }, S: { '01': 'Ocean and garden court', '02': 'Ocean and coast', '03': 'Garden court', '04': 'Coast', '05': 'Bay and sunset', '06': 'Bay, sunset and coast' } }
const DOOR = { T: { '01': [7.19, .9], '02': [7.19, -.9], '03': [0, 5.6], '04': [0, -5.6], '05': [-7.19, .9], '06': [-7.19, -.9] }, S: { '01': [1.6, 5.6], '02': [1.6, -5.6], '03': [-1.6, 5.6], '04': [-1.6, -5.6] }, P: { 1: [5.2, 3.8], 2: [5.2, -3.8] } }
const KIND = { T: M.homesT.map(([n, a, b]) => ({ n, a, b, beds: b - a > 16 ? 3 : 2, m2: b - a > 16 ? 258 : 156 })), S: M.homesS.map(([n, a, b]) => ({ n, a, b, beds: 4, m2: 336 })), P: [{ n: 1, a: 0, b: N / 2 }, { n: 2, a: N / 2, b: N }] }
// On the bridge's levels a public corridor runs from the lifts to the bridge: both towers for the sky club, the north tower for the bridge residence. The two homes beside it are a metre narrower.
const corridor = (tag, f) => f === M.FB || f === M.FB + 1 || (f === M.FB + 2 && tag === 'N') ? (tag === 'N' ? -1 : 1) : 0
const beside = (tag, f, n) => corridor(tag, f) === -1 ? n === '02' || n === '04' : corridor(tag, f) === 1 && (n === '01' || n === '03')
const OWN = Object.fromEntries(MINE.homes.filter(h => h.rooms?.length).map(h => [h.home, h]))   // the homes you added yourself, by number
const NAME = { PH: 'Penthouse One', PN: 'Penthouse Two' }   // the two homes on top of the north tower, south half and north half
const pline = P => P.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + (-p[1]).toFixed(1)).join('') + 'Z'
function outline(h, L = M.G) { const P = []; for (let i = h.a; i <= h.b; i++) P.push(at(L, i)); const p = P[0], q = P[P.length - 1]; const y = Math.sign(P[1][1]) * 5.6; if (Math.abs(p[1]) < .1 !== Math.abs(q[1]) < .1) P.push(Math.abs(p[1]) < .1 ? [q[0], 0] : [p[0], 0]); else if (Math.abs(p[1]) > .1) P.push([q[0], y], [p[0], y]); return P }   // the stretch of glass, closed along the walls between homes
const own = (no, kind) => OWN[no] ? { id: no, eyebrow: OWN[no].name ? `${kind} ${no}` : kind, name: OWN[no].name || no } : { eyebrow: kind, name: no }
function floorplan(kind, n, cor = 0) {   // the small plan on a home's card: ocean to the right, north up. cor: on the bridge's levels, the side on which the public corridor to the bridge runs, -1 south, 1 north
  const L = kind === 'P' ? M.P2 : M.G, br = n === 'BR', d = br ? [0, -8.1] : DOOR[kind][n], hall = br ? '<rect class="hall" x="-1.1" y="5.5" width="2.2" height="2.6"/><rect class="me" x="-1.1" y="8.1" width="2.2" height="8.6"/>' : cor ? `<rect class="hall" x="-1.1" y="${cor < 0 ? 5.5 : -16.6}" width="2.2" height="11.1"/>` : ''   // the bridge residence keeps its corridor to itself: its front door faces the lifts
  const bridge = br ? `<rect class="me" x="${M.XB[0]}" y="${M.CY - M.YB}" width="${M.XB[1] - M.XB[0]}" height="${2 * M.YB}"/>` : ''
  return `<svg viewBox="-33 -20.5 74 ${br ? 71 : 41}"><path class="slab" d="${pline(M.E)}"/>` + KIND[kind].map(h => `<path class="${h.n === n ? 'me' : 'unit'}" d="${pline(outline(h, L))}"/>`).join('') + (kind === 'P' ? '' : '<rect class="hall" x="-7.2" y="-5.6" width="14.4" height="11.2"/>') + hall + bridge +
    `<rect class="core" x="-5.2" y="-3.2" width="10.4" height="6.4"/><path class="lift" d="M1.95 -3.2h1.05v1.6h-1.05zM3.6 -3.2h1.05v1.6h-1.05zM1.95 1.6h1.05v1.6h-1.05zM3.6 1.6h1.05v1.6h-1.05z"/><circle class="door" cx="${d[0]}" cy="${-d[1]}" r="1.15"/><text x="32.4" y=".9">Ocean</text></svg>`
}
for (const [cy, nf, tag, tower] of [[M.CY, M.floors[0], 'N', 'North tower'], [-M.CY, M.floors[1], 'S', 'South tower']]) {
  for (let f = 0; f < nf; f++) { if (shared.has(f)) continue
    const kind = f >= M.SKY0 ? 'S' : 'T'
    for (const h of KIND[kind]) { const pts = []; for (let i = h.a; i <= h.b; i++) { const p = at(M.E, i); pts.push([p[0], p[1] + cy]) }
      home(curtain(pts, M.ZP + f * M.PIT - .35, M.ZP + f * M.PIT + M.PIT - .4), { ...own(`${tag}.${String(f).padStart(2, '0')}.${h.n}`, kind === 'S' ? 'Sky residence' : 'Residence'), plan: [kind, h.n, corridor(tag, f)], rows: [['Tower', `${tower}, level ${f}`], ['Home', `${h.beds} bedrooms, ${beside(tag, f, h.n) ? 325 : h.m2} m\u00b2`], ['View', VIEW[tag][h.n]]] }) } }
  for (const h of KIND.P) { const z = M.ZP + nf * M.PIT, mine = tag === 'N', pts = outline(h, M.P2).map(p => [p[0], p[1] + cy]); pts.push(pts[0])   // the top: two penthouses, half a floor each
    home(curtain(pts, z - .1, z + 5.1, true), { id: mine ? (h.n === 2 ? 'PH' : 'PN') : undefined, eyebrow: mine ? 'Signature home' : 'Penthouse', name: mine ? NAME[h.n === 2 ? 'PH' : 'PN'] : `Penthouse ${tag}.${h.n}`, plan: ['P', h.n], rows: [['Tower', `${tower}, level ${nf}`], ['Home', '3 bedrooms, 474 m\u00b2'], ['View', 'Ocean, bay and sunset'], ['Own', 'Two lifts, terrace, pool']] }) }
}
const box = (x0, x1, y) => [[x0, -y], [x1, -y], [x1, y], [x0, y], [x0, -y]], lev = f => M.ZP + f * M.PIT
home(curtain(box(M.XB[0], M.XB[1], M.YB), lev(M.FB + 2) - .35, lev(M.FB + 3) - .4, true), { id: 'BR', eyebrow: 'Signature home', name: 'The Bridge Residence', plan: ['S', 'BR', -1], rows: [['Place', `Between the towers, level ${M.FB + 2}`], ['Way in', 'Its own front door, facing the lifts'], ['Home', '3 bedrooms, 560 m\u00b2'], ['View', 'Ocean one side, sunset the other']] })
home(curtain(box(M.XB[0], M.XB[1], M.YB), lev(M.FB) - .35, lev(M.FB + 2) - .4), { eyebrow: 'For residents', name: 'The Sky Club', rows: [['Place', `Upper bridge, levels ${M.FB} and ${M.FB + 1}`], ['Above', 'The sky pool, level ' + (M.FB + 3)]] })
home(curtain(box(M.XB[0], M.XB[1], M.YB), lev(M.FB + 3) - .35, lev(M.FB + 3) + 1.3, true), { eyebrow: 'For residents', name: 'The Sky Pool', rows: [['Place', `On top of the bridge, level ${M.FB + 3}`], ['View', 'Ocean one side, sunset the other']] })
home(curtain(box(-6, 10.5, M.YB), lev(M.FG) - .35, lev(M.FG + 2) - .4), { eyebrow: 'For residents', name: 'Gym and Spa', rows: [['Place', `Lower bridge, levels ${M.FG} and ${M.FG + 1}`]] })
home(curtain(box(-53, -25.5, 17.4), 0, 9.7, true), { id: 'LB', eyebrow: 'The way in', name: 'The Lobby', rows: [['Place', 'Ground floor, from the road'], ['From here', 'A gallery to each tower\u2019s lifts']] })
for (const no in OWN) if (!homes.some(m => m.userData.id === no)) console.warn(`my-homes.json: there is no home ${no} in the towers. Its number stands on its card.`)
function aim(i) {   // the camera of ring picture i
  const a = 2 * Math.PI * i / M.NR, c = Math.cos(M.ringEl) * M.ringD
  cam.position.copy(B2T(c * Math.cos(a), c * Math.sin(a), M.ringTz + M.ringD * Math.sin(M.ringEl))); cam.up.set(0, 1, 0); cam.lookAt(B2T(0, 0, M.ringTz)); cam.updateMatrixWorld()
}

// ---------- inside: an all-round picture on a ball, looked at from its middle ----------
const pScene = new THREE.Scene(), FOV = 2 * Math.atan(18 / 22 / 1.6) * 180 / Math.PI, pCam = new THREE.PerspectiveCamera(FOV, 1.6, .1, 200)   // a 22 mm lens
const ball = () => { const g = new THREE.SphereGeometry(60, 96, 64), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, 1 - uv.getX(i)); return new THREE.Mesh(g, ballMaterial()) }
const under = ball(); pScene.add(under)
const view = { yaw: 0, pitch: 0, wy: 0, wp: 0, vy: 0, vp: 0, held: false }   // where the eye looks, where it is going, how fast it glides, and whether the hand set it moving
const HIGH = .8, soft = a => Math.abs(a) <= HIGH ? a : Math.sign(a) * (HIGH + (Math.abs(a) - HIGH) * .25), GLIDES = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : .32   // how far up and down one can look, giving way softly at the end; how many seconds a look glides on after it is let go
function look() { const c = Math.cos(view.pitch); pCam.lookAt(c * Math.cos(view.yaw), Math.sin(view.pitch), -c * Math.sin(view.yaw)) }
const into = makeInto(gl), tanOf = () => Math.tan(pCam.fov * Math.PI / 360) * 1.6   // the flight from the open apartment into a room, and out of it; half the width of what the eye sees
async function room(apt, key, p = PAN.find(q => q.apt === apt && q.key === key)) {   // makes a standing point ready: its picture, and the waves outside its windows
  const [o, w] = await Promise.all([into.room(`${apt}_${key}`, !!OWN[apt]), apt === 'lb' ? null : into.mask(`/sea/pano/${apt}_${key}.png`).catch(() => null)])
  const u = under.material.uniforms; if (u.sea.value !== u.none.value) u.sea.value.dispose(); u.map.value = o.y; u.col.value = o.c; u.yc.value = 1; u.sea.value = w || u.none.value; u.eye.value.set(...p.at); u.opacity.value = 1; into.hold(`${apt}_${key}`); return o
}
function lens(p) { pCam.fov = p.fov === 78.6 ? FOV : 2 * Math.atan(Math.tan(p.fov * Math.PI / 360) / 1.6) * 180 / Math.PI; pCam.updateProjectionMatrix() }   // halls and small rooms are looked at a little wider
function stand(yaw, pitch) { view.vy = view.vp = 0; view.held = false; view.auto = null; view.wy = view.yaw = yaw; view.wp = view.pitch = pitch; look() }

function size() {
  const W = innerWidth, H = innerHeight, d = Math.min(devicePixelRatio, 2), k = Math.max(W / 1.6, H); rect = { w: k * 1.6 * d, h: k * d, x: (W - k * 1.6) / 2 * d, y: (H - k) * .3 * d }   // in a wide window more is cut from the bottom than from the top, so the top of the towers stays in view
  stage.width = W * d; stage.height = H * d; const g = gl.domElement, box = { position: 'fixed', left: rect.x / d + 'px', top: rect.y / d + 'px', width: rect.w / d + 'px', height: rect.h / d + 'px' }; for (const e of [g, $('#pins'), $('#sea')]) Object.assign(e.style, box); sea.size(rect.w / d, rect.h / d, d); gl.setPixelRatio(d); gl.setSize(rect.w / d, rect.h / d, false); draw(shown); drawnAt = null; rest.key = ''; paint()
}
function paint() { if (mode === 'inside') { under.material.uniforms.t.value = performance.now() / 1000 * SPEED + 400; gl.render(pScene, pCam) } else gl.render(scene, cam) }

// ---------- state ----------
const cls = document.body.classList
let mode = 'hero', turn = 0, turnWant = 0, vel = 0, hot = null, drag = null, moved = 0, inId = null, tab = 'homes', pinned = null, homeward = false
const FACING = ['From the ocean', 'From the park', 'From the bay', 'From the coast']
const COUNT = homes.filter(m => m.userData.plan).length   // every home has a plan on its card; the club, the gym and the lobby do not
// What the card says while no home is under the mouse. The menu chooses which.
const club = new THREE.Mesh(mergeGeometries(['The Sky Pool', 'The Sky Club', 'Gym and Spa', 'The Lobby'].map(n => homes.find(m => m.userData.name === n).geometry)), hide)   // everything the residents share, lit together
club.userData = { eyebrow: 'For residents', name: 'Shared by every home', rows: [[`Level ${M.FB + 3}`, 'Sky pool, on top of the bridge'], [`Level ${M.FB}`, 'Sky club, two floors'], [`Level ${M.FG}`, 'Gym and spa, two floors'], ['Ground', 'Lobby, from the road']], hint: '' }
const IDLE = {
  homes: () => ({ eyebrow: `${COUNT} residences`, name: 'Choose a home', hint: 'Drag to turn the towers. Every residence lights as you pass.' }),
  club: () => club.userData,
  ask: () => ({ eyebrow: 'By appointment', name: 'Book a viewing', hint: '' }),
}
function setInfo(h) {
  $('#i-form').hidden = !!h || tab !== 'ask'; const c = h || IDLE[tab]()
  $('#i-eyebrow').textContent = c.eyebrow; $('#i-title').textContent = c.name; $('#i-plan').innerHTML = c.plan ? floorplan(...c.plan) : ''; $('#i-plan').classList.toggle('tall', c.id === 'BR')
  $('#i-rows').innerHTML = (c.rows || []).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')
  $('#i-hint').textContent = c.hint ?? (c.id ? 'Select to enter.' : '')
}
// The home itself, from above, on the right: a light drawing or a dark one, chosen with the two circles under it.
const hp = $('#hp'); let planKey = '', exit = null
function showPlan(h) { const on = !!(h && h.plan); hp.classList.toggle('on', on); if (!on) return; const k = layoutOf(...h.plan).join(); if (k !== planKey) { planKey = k; $('#hp-plan').innerHTML = homeplan(M, ...h.plan) } }
document.querySelectorAll('#hp-skins button').forEach(b => { b.onclick = () => { hp.className = 'on ' + b.dataset.skin } })
function towardPlan(e) {   // the mouse has left the home: is it on its way to the circles, or already there? Then the home stays lit. The way is everything between the point where it left the building and the drawing
  if (!hot || !hot.userData.plan || !exit) return false
  const r = hp.getBoundingClientRect(), l = r.left - 24, t = r.top - 24, q = { x: e.clientX, y: e.clientY }; if (q.x >= l && q.y >= t) return true
  const C = [[l, t], [innerWidth, t], [innerWidth, innerHeight], [l, innerHeight]].map(([x, y]) => ({ x, y })), turn3 = (a, b) => (b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x)
  return C.some((c, i) => { const d = C[(i + 1) % 4], s = [turn3(exit, c), turn3(c, d), turn3(d, exit)]; return s.every(v => v >= 0) || s.every(v => v <= 0) })
}
function light(m) { m = m || pinned; if (m === hot) return; hot = m; if (m?.userData.id === 'LB') lobbyReady(); if (OWN[m?.userData.id]) into.room(`${m.userData.id}_${OWN[m.userData.id].rooms[0].key}`, true).catch(() => {}); lit.visible = !!m; if (m) { lit.geometry = m.geometry; rim.geometry = m.userData.rim ??= new THREE.EdgesGeometry(m.geometry, 40) } cls.toggle('hot', !!m && m !== pinned); setInfo(m && m.userData); showPlan(m && m.userData); paint() }
const ray = new THREE.Raycaster(), ptr = new THREE.Vector2()
function pick(e) { const r = gl.domElement.getBoundingClientRect(); ptr.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(ptr, cam); const h = ray.intersectObjects(homes, false)[0]; return h ? h.object : null }

const compass = i => { $('#compass').style.setProperty('--turn', i / M.NR); const q = Math.round(i / M.NR * 4) % 4; $('#facing').textContent = FACING[q] }   // which side you are looking from
// How turning feels. TURN: how much of a full turn a drag across the whole window makes. GLIDE: how long it carries on after you let go (closer to 1 = longer).
const TURN = .42, GLIDE = .93, FAST = 100, LEAD = 12   // FAST: the most pictures a second it turns, faster than that the eye sees jumps; LEAD: how many pictures the turn may still have to go when the scrolling stops
let drawnAt = null
// At rest the towers are shown sharper: a picture half as wide again, made for the still view only, comes in softly over the moving one. In motion the lighter pictures play.
const REST = { ring: [], arrive: [] }, rest = { key: '', im: null, k: 0, t: 0 }
const restOf = (dir, i) => { const q = REST[dir], im = q[i] ??= Object.assign(new Image(), { src: `/film/${dir}_rest/${String(i).padStart(3, '0')}.jpg` }); im.ok ??= im.decode().then(() => { im.ready = true }, () => { delete q[i] }); const kept = Object.keys(q); if (kept.length > 6) delete q[kept.find(n => +n !== i && +n !== 0)]; return im }
function sharpen(dir, i, under, dt) {   // called every frame while the camera stands still on picture i
  const key = dir + i; if (rest.key !== key) Object.assign(rest, { key, im: null, k: 0, t: 0 })
  if (rest.k >= 1 || (rest.t += dt) < .12) return
  if (!rest.im) rest.im = restOf(dir, i)
  if (!rest.im.ready) return
  rest.k = Math.min(1, rest.k + dt / .3); ctx.drawImage(under, rect.x, rect.y, rect.w, rect.h); ctx.globalAlpha = ease(rest.k); ctx.drawImage(rest.im, rect.x, rect.y, rect.w, rect.h); ctx.globalAlpha = 1
}
let way = 1, landed = -1, landing = 0   // which way the turn goes, the picture it has come to rest on, and how long it has been trying to
function showTurn(t) {   // the building at any angle: between two pictures the exact angle is worked out from both (between.js); only until those are ready is the next one laid over the first
  const a = ((t % M.NR) + M.NR) % M.NR, i = Math.floor(a) % M.NR, f = a - Math.floor(a); const go = drawnAt === null ? 0 : t - drawnAt; if (go) { way = Math.sign(go); landing = 0 } landed = -1
  if (!sea.turnTo('ring', a, { dir: way, speed: Math.abs(go) * 60 })) { draw(RING.im[i]); if (f > .02) { ctx.globalAlpha = f; draw(RING.im[(i + 1) % M.NR]); ctx.globalAlpha = 1; sea.show('ring', a, RING.im[i]) } }
  aim(a); paint(); sea.draw(); compass(Math.round(a) % M.NR); drawnAt = t; rest.key = ''
}
// The opening. p: how far the camera has come, 0 the first picture, 1 facing the towers. SWIPE: how much scroll the whole way takes. PACE: the fastest it may go, in pictures a second.
const SWIPE = 1100, PACE = 32
let p = 0, pWant = 0, pv = 0, pDir = 0, pShown = -1, before = 0, lastWheel = 0, swipe = 0, locked = false, ringReady = false
function land(i, dt) {   // the turn has come to rest on picture i: the picture itself takes over, and then its sharper one
  const im = RING.im[i]; if (landed === i) return sharpen('ring', i, im, dt); if (im.landing) return
  if (sea.bent && !sea.sharp && (landing += dt) < .8) return   // wait for the sharper picture to have come in
  const sharp = sea.sharp, fine = restOf('ring', i); im.landing = true
  const go = () => { im.landing = false; if (mode !== 'orbit' || drag || turn !== drawnAt || ((turn % M.NR) + M.NR) % M.NR !== i) return; draw(im); landed = i; if (sharp && fine.ready) { ctx.drawImage(fine, rect.x, rect.y, rect.w, rect.h); Object.assign(rest, { key: 'ring' + i, im: fine, k: 1, t: 1 }) } }
  Promise.all([im.decode(), fine.ok]).then(go, go)
}
function showHero() {   // on the way, too, every angle between two pictures is worked out
  const a = p * (M.NA - 1), i = Math.floor(a), f = a - i; if (p === 0 || !sea.turnTo('arrive', a, { dir: pDir || 1, loop: false, speed: 99 })) { draw(ARR.im[i]); if (f > .02) { ctx.globalAlpha = f; draw(ARR.im[i + 1]); ctx.globalAlpha = 1; sea.show('arrive', a, ARR.im[i]) } }
  sea.draw(); document.body.style.setProperty('--p', p.toFixed(4)); pShown = p; rest.key = '' }
function toFront() { pDir = 1; pWant = 1; lastWheel = 0 }
function toHero() { pinned = null; setTab('homes'); light(null); mode = 'hero'; cls.remove('orbit', 'hot'); cls.add('hero'); turn = turnWant = vel = 0; homeward = false; p = 1; pv = 0; pDir = -1; pWant = 0; pShown = -1 }   // from the front of the towers back to the opening picture
function heroStep(dt) {
  if (pDir && performance.now() - lastWheel > 160) pWant = pDir > 0 ? 1 : 0   // once set moving, the camera finishes the way by itself
  const top = PACE / (M.NA - 1); pv += (clamp((pWant - p) * 4, -top, top) - pv) * (1 - Math.exp(-dt * 16)); p = sea.reach('arrive', p * (M.NA - 1), clamp(p + pv * dt) * (M.NA - 1), false) / (M.NA - 1); if (Math.abs(pWant - p) < .0015 && Math.abs(pv) < .02) { p = pWant; pv = 0; if (p === 0) pDir = 0 }
  if (p !== pShown) showHero(); else if (p === 0) sharpen('arrive', 0, ARR.im[0], dt)
  if (p === 1 && pWant === 1 && ringReady) { cls.remove('hero'); locked = true; toOrbit() }   // the last arrival picture and ring picture 0 share one camera, so nothing jumps
}
function tick(ms = performance.now()) {
  const dt = Math.min(.05, (ms - before) / 1000); before = ms
  if (mode === 'hero') heroStep(dt)
  if (mode === 'orbit') {
    const g = dt * 60; if (!drag) { turnWant += vel * g; vel *= GLIDE ** g; if (Math.abs(vel) < .015 && performance.now() - lastWheel > 160) { vel = 0; const r = Math.round(turnWant), off = r - turnWant; turnWant = Math.abs(off) < .004 ? r : turnWant + off * (1 - .88 ** g) } }   // it comes to rest exactly on a picture
    const to = turn + clamp((turnWant - turn) * (1 - .8 ** g), -FAST * dt, FAST * dt); turn = sea.reach('ring', turn, Math.abs(turnWant - to) < .004 ? turnWant : to)   // counted in seconds, so a late picture does not change the speed
    if (turn !== drawnAt || sea.coming) showTurn(turn); else if (!drag && turn === turnWant && Number.isInteger(turn)) { land(((turn % M.NR) + M.NR) % M.NR, dt) }
    if (homeward && Math.abs(turnWant - turn) < .3) toHero()
  } else if (mode === 'inside') {
    if (view.auto) { const u = view.auto, k = ease((performance.now() - u.t0) / u.ms); view.wy = u.y0 + u.dy * k; view.wp = u.p0 + u.dp * k; if (k >= 1) view.auto = null }
    else if (!drag) {   // let go: it leaves the hand at the hand's own speed and slows down; counted in seconds, so a late picture does not change the speed
      if (view.vy || view.vp) { const g = Math.exp(-dt / GLIDES); view.wy += view.vy * GLIDES * (1 - g); view.wp += view.vp * GLIDES * (1 - g); view.vy *= g; view.vp *= g; if (Math.hypot(view.vy, view.vp) < .004) view.vy = view.vp = 0 }
      if (Math.abs(view.wp) > HIGH) { view.vp = 0; view.wp += (Math.sign(view.wp) * HIGH - view.wp) * (1 - Math.exp(-dt * 10)) }
    }
    const k = view.held ? 1 : 1 - Math.exp(-dt / .055); view.yaw += (view.wy - view.yaw) * k; view.pitch += (view.wp - view.pitch) * k; look(); paint()   // in the hand the picture is the hand; only the trackpad and the opening turn are eased
  }
  into.pump(); sea.draw(true); requestAnimationFrame(tick)   // the sea never stops, whatever else is standing still
}
addEventListener('wheel', e => {
  e.preventDefault(); const now = performance.now(), across = Math.abs(e.deltaX) > Math.abs(e.deltaY), d = clamp(across ? e.deltaX : e.deltaY, -90, 90)
  if (now - lastWheel > 180 || d * swipe < 0 || Math.abs(d) > Math.abs(swipe) * 1.5 + 4) locked = false; lastWheel = now; swipe = d; if (locked) return   // what is left of a swipe after the camera has arrived does not turn the towers; a new swipe, or one the other way, does at once
  const step = d / innerWidth * M.NR * TURN
  if (mode === 'hero') { pDir = Math.sign(d) || pDir; pWant = clamp(pWant + d / SWIPE) }
  else if (mode === 'orbit') { turnWant = clamp(turnWant + step, turn - LEAD, turn + LEAD); vel = 0; homeward = false; light(null) }   // two fingers on the trackpad, or the wheel, turn the towers round and round, either way
  else if (mode === 'inside') { view.auto = null; view.vy = view.vp = 0; view.held = false; view.wy -= clamp(e.deltaX, -240, 240) * .0011; view.wp = clamp(view.wp + clamp(e.deltaY, -240, 240) * .0009, -HIGH, HIGH) }
}, { passive: false })
addEventListener('keydown', e => { if (e.target.closest('input') || e.key === ' ' && e.target.closest('button')) return; if (['ArrowDown', 'PageDown', ' '].includes(e.key) && mode === 'hero') toFront(); else if (mode === 'orbit' && ['ArrowDown', 'PageDown', 'ArrowUp', 'PageUp'].includes(e.key)) { turnWant = Math.round(turnWant) + (e.key.endsWith('Down') ? 4 : -4); vel = 0; homeward = false; light(null) } })   // the keys that scroll a page do what scrolling does
stage.addEventListener('pointerdown', e => { if (mode === 'hero') toFront(); if (mode !== 'orbit') return; homeward = false; if (tab === 'ask') setTab('homes'); drag = { x: e.clientX, t: turnWant, at: 0 }; moved = 0; vel = 0; stage.setPointerCapture(e.pointerId); document.body.classList.add('drag') })
stage.addEventListener('pointermove', e => {
  if (mode !== 'orbit') return
  if (drag) { const dx = e.clientX - drag.x; moved = Math.max(moved, Math.abs(dx)); const t = drag.t - dx / innerWidth * M.NR * TURN; vel = clamp(t - turnWant, -.7, .7); drag.at = performance.now(); turnWant = t; if (moved > 4) light(null) } else if (tab !== 'ask') { const m = pick(e); if (m) exit = { x: e.clientX, y: e.clientY }; if (m || !towardPlan(e)) light(m) }
})
stage.addEventListener('pointerup', e => { if (mode !== 'orbit') return; document.body.classList.remove('drag'); const was = drag; drag = null; if (was && performance.now() - was.at > 90) vel = 0; if (was && moved <= 4) { vel = 0; const m = pick(e); if (m && m.userData.id) enter(m.userData.id); else light(m) } })
stage.addEventListener('pointerleave', e => { if (mode === 'orbit' && !drag && !(e.relatedTarget && hp.contains(e.relatedTarget))) light(null) })
document.querySelectorAll('.stat').forEach(e => { e.textContent = COUNT })
// ---------- the menu: it speaks through the building and the same card, there is no list ----------
// Residences: the towers. Amenities: everything shared lights up. Inquire: a short form, sent nowhere.
function setTab(k) { tab = k; pinned = k === 'club' ? club : null; document.querySelectorAll('#nav button').forEach(b => b.classList.toggle('on', b.dataset.tab === k)); hot = undefined; light(null) }
document.querySelectorAll('#nav button').forEach(b => { b.onclick = () => { if (mode !== 'hero' && mode !== 'orbit') return; const k = b.dataset.tab; homeward = false; setTab(k); if (mode === 'hero') toFront() } })
$('#i-form').onsubmit = e => { e.preventDefault(); $('#i-title').textContent = 'Thank you'; $('#i-hint').textContent = 'We will be in touch.'; $('#i-form').hidden = true; $('#i-form').reset() }
$('#mark').innerHTML = logo('ASHIKA TOWER')
function goHome() { light(null); vel = 0; turnWant = Math.round(turn / M.NR) * M.NR; homeward = true }   // back to the front, then back to the opening
$('#mark').onclick = () => { if (mode === 'orbit') goHome(); else if (mode === 'hero') { pDir = -1; pWant = 0; lastWheel = 0 } else if (mode !== 'fly') $('#back').click() }
const glc = gl.domElement   // inside, dragging looks round
glc.addEventListener('pointerdown', e => { if (mode !== 'inside') return; view.auto = null; view.vy = view.vp = 0; view.wy = view.yaw; view.wp = view.pitch; view.held = true; drag = { x: e.clientX, y: e.clientY, yaw: view.yaw, pitch: view.pitch, way: [[e.timeStamp, view.yaw, view.pitch]] }; glc.setPointerCapture(e.pointerId); document.body.classList.add('drag') })
glc.addEventListener('pointermove', e => {
  if (mode !== 'inside' || !drag) return
  const f = pCam.fov * Math.PI / 180 / glc.getBoundingClientRect().height, w = drag.way; view.wy = drag.yaw + (e.clientX - drag.x) * f; view.wp = soft(drag.pitch + (e.clientY - drag.y) * f)
  w.push([e.timeStamp, view.wy, view.wp]); while (w.length > 2 && e.timeStamp - w[0][0] > 90) w.shift()   // the last moments of the way, to know the speed at which it is let go
})
const letGo = e => {
  const w = drag?.way; drag = null; document.body.classList.remove('drag'); if (!w || !GLIDES || mode !== 'inside') return
  const a = w[0], b = w[w.length - 1], s = (b[0] - a[0]) / 1000; if (s > .01 && e.timeStamp - b[0] < 60) { view.vy = clamp((b[1] - a[1]) / s, -3, 3); view.vp = clamp((b[2] - a[2]) / s, -2, 2) }   // held still before letting go: it stays where it is
}
glc.addEventListener('pointerup', letGo); glc.addEventListener('pointercancel', letGo)

// ---------- going in and coming back ----------
const NAMES = { PH: [NAME.PH, `Level ${M.floors[0]}, north tower, south half`, 'ph'], PN: [NAME.PN, `Level ${M.floors[0]}, north tower, north half`, 'pn'], BR: ['The Bridge Residence', `Level ${M.FB + 2}, under the sky pool`, 'rs'], LB: ['The Lobby', 'Ground floor, from the road', 'lb'] }
async function play(s, a, b, fps) {   // a flight, from picture a to picture b, either way, `fps` pictures a second; every place between two pictures is worked out from both (between.js), so it moves on every frame of the screen
  await sea.fetchAll(s.dir); s.im[b].decode().catch(() => {}); const dir = Math.sign(b - a); let x = a, t = performance.now()
  for (;;) {
    if (x === b) { draw(s.im[b]); sea.draw(); return }
    if (!sea.turnTo(s.dir, x, { dir, loop: false, speed: 99 })) draw(s.im[Math.round(x)]); sea.draw(); await next()
    const now = performance.now(), go = x + dir * Math.min(.05, (now - t) / 1000) * fps; t = now; x = sea.reach(s.dir, x, dir > 0 ? Math.min(b, go) : Math.max(b, go), false)
  }
}
const LAST = () => RISE[inId].im[RISE[inId].n - 1]
function toOrbit(i = 0) { cls.remove('fly', 'inside', 'plan'); turn = turnWant = i; vel = 0; showTurn(i); for (const s of ['fly_ph', 'rise_ph', 'rise_rs']) sea.drop(s); if (i === 0) sea.near('arrive', M.NA - 1, -1, false); mode = 'orbit'; cls.add('orbit'); setInfo(null); paint(); glc.style.opacity = 1 }
function setPins(id) {   // the numbered points and the small captions of one apartment; made before the plan shows, so they can fade in one after another
  $('#pins').innerHTML = PL[id].pins.map((p, i) => `<button class="pin${rect.x + p.x * rect.w > stage.width * .74 ? ' l' : ''}" data-k="${p.key}" style="left:${p.x * 100}%;top:${p.y * 100}%;--i:${i}"><i>${String(i + 1).padStart(2, '0')}</i><span>${p.title}</span></button>`).join('')
    + (PL[id].labels || []).map((l, i) => `<em class="tag" style="left:${l.x * 100}%;top:${l.y * 100}%;--i:${i}">${l.text}</em>`).join('')
  $('#pins').querySelectorAll('.pin').forEach(b => { b.onclick = () => openRoom(b.dataset.k); b.onpointerenter = () => { if (mode === 'plan') into.room(`${NAMES[id][2]}_${b.dataset.k}`).catch(() => {}) } })   // a room starts loading when the mouse comes to its point
  const nb = NEXT[id]; if (nb) { $('#pins').insertAdjacentHTML('afterbegin', `<svg class="next" viewBox="0 0 1000 625" preserveAspectRatio="none"><polygon points="${PL[id].other.map(p => `${p[0] * 1000},${p[1] * 625}`).join(' ')}"/></svg><button class="nextname" style="left:${PL[id].at.x * 100}%;top:${PL[id].at.y * 100}%">${NAME[nb]}<small>Select to light it</small></button>`); for (const e of $('#pins').querySelectorAll('.next polygon,.nextname')) e.onclick = () => swap(nb) }
}
const NEXT = { PH: 'PN', PN: 'PH' }
async function swap(id) {   // from one penthouse to its neighbour: the lights go down in one and up in the other
  if (mode !== 'plan') return; mode = 'fly'; const from = TOP[inId]; cls.remove('plan'); cls.add('fly'); $('#inside').style.opacity = 0; await needTop(id); inId = id; setPins(id); await dissolve(from, TOP[id], 900); toPlan()
}
function toPlan() {   // the apartment open, from above
  if (inId === 'BR') sea.near('rise_rs', RISE.BR.n - 1, -1, false); else { sea.near('fly_ph', PL[inId].F0, -1, false); sea.near('rise_ph', RISE.PH.n - 1, -1, false) }   // the way back is made ready
  into.plan(NAMES[inId][2]).catch(() => {}); into.warm(); mode = 'plan'; cls.remove('fly', 'inside'); cls.add('plan'); glc.style.opacity = 0; draw(TOP[inId])
  $('#in-title').textContent = NAMES[inId][0]; $('#in-eyebrow').textContent = NAMES[inId][1]; $('#in-hint').textContent = 'Choose a room'; $('#back').innerHTML = '&larr;&ensp;Back to the towers'; $('#inside').style.opacity = 1
}
async function turnRing(to) { to += Math.round((turn - to) / M.NR) * M.NR; while (Math.abs(turn - to) > .5) { turn = sea.reach('ring', turn, turn + Math.sign(to - turn) * Math.min(1.6, Math.abs(to - turn))); if (Math.abs(turn - to) <= .5) turn = to; showTurn(turn); await next() } }   // turn the building to picture `to`, the short way
const LBI = M.NR / 2   // the picture seen from the bay, facing the lobby
const lobbyReady = () => { into.warm(); into.plan('lb').catch(() => {}); into.room('lb_lobby').catch(() => {}) }   // its pictures start loading when the mouse comes to it
async function lobby() {   // from the road, straight in through the front doors
  mode = 'fly'; inId = 'LB'; here = PAN.find(q => q.apt === 'lb'); light(null); cls.remove('orbit', 'hot'); cls.add('fly'); lit.visible = false; paint(); lobbyReady(); await turnRing(LBI); glc.style.opacity = 0
  await through('LB', here, 0); covered(); $('#in-title').textContent = NAMES.LB[0]; $('#in-eyebrow').textContent = NAMES.LB[1]; $('#in-hint').textContent = 'Drag to look around'; $('#back').innerHTML = '&larr;&ensp;Back to the towers'
  mode = 'inside'; cls.remove('fly'); cls.add('inside'); $('#inside').style.opacity = 1
}
async function enter(id) {
  if (id === 'LB') return lobby()
  if (OWN[id]) return openOwn(id)
  mode = 'fly'; inId = id; light(null); cls.remove('orbit', 'hot'); cls.add('fly'); lit.visible = false; paint(); setPins(id); await Promise.all([id === 'BR' ? 0 : FLY.PH.load(), RISE[id].load(), needTop(id), id === 'BR' ? 0 : sea.fetchAll('fly_ph'), sea.fetchAll(RISE[id].dir)])
  sea.drop('arrive'); if (id !== 'BR') sea.near('fly_ph', 0, 1, false); sea.near(RISE[id].dir, 0, 1, false)
  await turnRing(0)   // turn to the front first
  turn = turnWant = 0; glc.style.opacity = 0
  if (id === 'BR') { await play(RISE.BR, 0, RISE.BR.n - 1, 24); draw(DECK); await wait(200); await dissolve(DECK, TOP.BR, 1500) }   // straight up over both towers, down to the pool, and the pool quietly fades away
  else { await play(FLY.PH, 0, PL[id].F0, 26); await play(RISE[id], 0, RISE[id].n - 1, 26); await dissolve(LAST(), TOP[id], 800) }   // up to the apartment, above it, and its roof fades away
  toPlan()
}
let here = null   // the standing point one is at
const covered = () => { ctx.fillStyle = '#0b0c10'; ctx.fillRect(0, 0, stage.width, stage.height); shown = null; sea.hide() }   // nothing is needed under a room
async function through(id, p, from) {   // one movement between the open apartment (0) and the standing point p (1); back out it starts from wherever one is looking
  const apt = NAMES[id][2], planO = await into.plan(apt); let ready = null; const got = from ? into.room(`${apt}_${p.key}`) : room(apt, p.key); got.then(o => { ready = o })
  if (from) await got; else { lens(p); stand(p.yaw, p.pitch) }
  const turnBy = into.start({ topK: apt, cam0: id === 'LB' ? CAMS.ring[LBI] : CAMS.top[['PH', 'PN', 'BR'].indexOf(id)], planO, roomO: ready, at: p.at, yaw: view.yaw, pitch: view.pitch, tan: tanOf() }), ms = (from ? 1700 : 2300) + 350 * turnBy / Math.PI + (id === 'LB' ? 900 : 0); let k = from, t = performance.now(), pace = from, seen = from
  into.draw(k); glc.style.transition = 'none'; glc.style.opacity = seen
  for (;;) {
    await next(); const now = performance.now(), dt = Math.min(34, now - t); t = now; if (ready && !from) into.give(ready)
    pace += ((ready || !into.needs(k) ? 1 : 0) - pace) * (1 - Math.exp(-dt / 90)); k = clamp(k + (from ? -1 : 1) * dt / ms * pace); into.draw(k); if (seen < 1) { seen = Math.min(1, seen + dt / 110); glc.style.opacity = seen }   // the live waves fade out under it
    if (k === 1 - from) break
  }
  glc.style.transition = ''
}
async function faceBack(p) {   // the head turns to where it looked on the way in
  const y0 = view.yaw, p0 = view.pitch, dy = p.yaw + Math.round((y0 - p.yaw) / 2 / Math.PI) * 2 * Math.PI - y0, dp = p.pitch - p0, by = Math.hypot(dy, dp), t0 = performance.now(), ms = by < .02 ? 0 : 260 + 640 * by / Math.PI
  for (;;) { const k = ms ? clamp((performance.now() - t0) / ms) : 1; view.yaw = y0 + dy * ease(k); view.pitch = p0 + dp * ease(k); look(); under.material.uniforms.t.value = performance.now() / 1000 * SPEED + 400; gl.render(pScene, pCam); if (k >= 1) return; await next() }
}
async function openRoom(key) {   // from the open apartment into one of its rooms
  if (mode !== 'plan') return; mode = 'fly'; cls.remove('plan'); cls.add('fly'); $('#inside').style.opacity = 0; const pin = PL[inId].pins.find(p => p.key === key); here = PAN.find(q => q.apt === NAMES[inId][2] && q.key === key)
  await through(inId, here, 0); covered()
  $('#in-title').textContent = pin.title; $('#in-eyebrow').textContent = NAMES[inId][0]; $('#in-hint').textContent = 'Drag to look around'; $('#back').innerHTML = '&larr;&ensp;Back to the plan'
  mode = 'inside'; cls.remove('fly'); cls.add('inside'); $('#inside').style.opacity = 1
}
// Your own homes: no flight, because a flight needs pictures of its own. The towers fade softly into the room, and from room to room it is the same quiet fade.
async function fade(from, to, ms) {
  glc.style.transition = 'none'; const t0 = performance.now()
  for (;;) { const k = clamp((performance.now() - t0) / ms); glc.style.opacity = from + (to - from) * ease(k); under.material.uniforms.t.value = performance.now() / 1000 * SPEED + 400; gl.render(pScene, pCam); if (k >= 1) break; await next() }
  glc.style.transition = ''
}
const missing = no => { const h = homes.find(m => m.userData.id === no); light(h); $('#i-hint').textContent = `Its picture is not there yet: npm run render -- home ${no} --quick` }
async function openOwn(id, r = OWN[id].rooms[0]) {
  const inside = mode === 'inside', p = PAN.find(q => q.apt === id && q.key === r.key) ?? { yaw: -(r.look ?? 0) * Math.PI / 180, pitch: 0, fov: 78.6, at: [0, 0, 0] }; mode = 'fly'; inId = id
  if (!inside) { light(null); cls.remove('orbit', 'hot'); cls.add('fly'); lit.visible = false; paint() }
  try { await into.room(`${id}_${r.key}`, true) } catch { console.warn(`public/pano/${id}_${r.key}.jpg is not there yet`); if (inside) { mode = 'inside'; $('#in-hint').textContent = `The picture of this room is not there yet: npm run render -- home ${id}` } else { toOrbit(Math.round(turn)); missing(id) } return }
  if (inside) await fade(1, 0, 260); else { glc.style.transition = 'none'; glc.style.opacity = 0 }
  await room(id, r.key, p); lens(p); stand(p.yaw, p.pitch); here = p; await fade(0, 1, inside ? 420 : 800); covered()
  $('#in-title').textContent = r.title; $('#in-eyebrow').textContent = OWN[id].name || id; $('#in-hint').textContent = 'Drag to look around'; $('#back').innerHTML = '&larr;&ensp;Back to the towers'
  const L = OWN[id].rooms, bar = $('#rooms'); bar.replaceChildren(...(L.length > 1 ? L : []).map(q => { const b = document.createElement('button'); b.className = 'pill' + (q === r ? ' on' : ''); b.textContent = q.title; b.onclick = () => { if (mode === 'inside' && q !== r) openOwn(id, q) }; return b }))
  mode = 'inside'; cls.remove('fly'); cls.add('inside'); $('#inside').style.opacity = 1
}
async function closeOwn() { mode = 'fly'; $('#inside').style.opacity = 0; const i = ((Math.round(turn) % M.NR) + M.NR) % M.NR; draw(RING.im[i]); await fade(1, 0, 600); $('#rooms').replaceChildren(); toOrbit(Math.round(turn)) }
$('#back').onclick = async () => {
  if (mode === 'inside' && OWN[inId]) return closeOwn()
  if (mode === 'inside' && inId === 'LB') { mode = 'fly'; $('#inside').style.opacity = 0; draw(RING.im[LBI]); await faceBack(here); await through('LB', here, 1); cls.remove('inside'); cls.add('fly'); into.forget('lb'); return toOrbit(LBI) }   // the lobby: back out to the road side
  if (mode === 'inside') { mode = 'fly'; $('#inside').style.opacity = 0; draw(TOP[inId]); await through(inId, here, 1); cls.remove('inside'); return toPlan() }   // a room: back to the open apartment
  if (mode === 'plan') { mode = 'fly'; cls.remove('plan'); cls.add('fly'); $('#inside').style.opacity = 0; if (inId === 'BR') await dissolve(TOP.BR, DECK, 700); else await dissolve(TOP[inId], LAST(), 450); await play(RISE[inId], RISE[inId].n - 1, 0, 60); if (inId !== 'BR') await play(FLY.PH, PL[inId].F0, 0, 60); toOrbit() }
}

// ---------- start: the opening picture is on screen as soon as it has loaded; the rest of the way, the ring and the flights load behind it ----------
window.site = { sea, M, homes, PAN, PL, view, get mode() { return mode }, get turn() { return turn }, set turn(v) { turnWant = v }, get p() { return p }, enter, pick, room, openRoom, into }
addEventListener('resize', size); size()
setTab('homes'); compass(0); const arrived = ARR.load(); into.warm(); while (into.busy) into.pump(); await ARR.got[0]; showHero(); cls.add('hero'); $('#load').classList.add('done'); tick()
arrived.then(() => sea.fetchAll('arrive')).then(() => { sea.near('arrive', 0, 1, false); return Promise.all([RING.load(), sea.fetchAll('ring')]) }).then(() => { ringReady = true; sea.near('ring', 0, 1, true); return FLY.PH.load() }).then(() => RISE.PH.load()).then(() => needTop('PH')).then(() => needTop('PN')).then(() => RISE.BR.load()).then(() => needTop('BR')).then(() => sea.fetchAll('fly_ph')).then(() => sea.fetchAll('rise_ph')).then(() => sea.fetchAll('rise_rs'))
