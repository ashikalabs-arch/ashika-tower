// A home from above, drawn as lines: walls, doors, furniture, terrace. Metres, ocean to the right, north up. Five layouts for all the homes: each is drawn once and mirrored for the other sides of the tower.
// The penthouses and the bridge residence are drawn from the real model, piece by piece (penthouse.py, and the bridge residence seen from above).
const n2 = v => +v.toFixed(2)
const line = (x0, y0, x1, y1) => `M${n2(x0)} ${n2(y0)}L${n2(x1)} ${n2(y1)}`
const box = (x0, y0, x1, y1, r = .08) => `<rect x="${n2(x0)}" y="${n2(y0)}" width="${n2(x1 - x0)}" height="${n2(y1 - y0)}" rx="${r}"/>`
const oval = (x, y, a, b = a) => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}"/>`
const turn = (x, y, deg, s) => `<g transform="translate(${x} ${y}) rotate(${deg})">${s}</g>`   // a piece drawn round its own middle, then put in place
// furniture, each facing +y
const chair = (x, y, d) => turn(x, y, d, box(-.23, -.22, .23, .22, .1) + `<path d="M-.23 -.28H.23"/>`)
const armchair = (x, y, d) => turn(x, y, d, box(-.42, -.42, .42, .42, .16) + box(-.27, -.24, .27, .42, .1))
const sofa = (x, y, d, w) => turn(x, y, d, box(-w / 2, -.48, w / 2, .48, .14) + box(-w / 2 + .2, -.24, w / 2 - .2, .48, .08) + [...Array(Math.round(w / .95) - 1)].map((_, i, a) => `<path d="M${n2(-w / 2 + .2 + (w - .4) * (i + 1) / (a.length + 1))} -.24V.48"/>`).join(''))
const bed = (x, y, d, w = 1.8) => turn(x, y, d, box(-w / 2, 0, w / 2, 2.1, .1) + box(-w / 2 + .12, .12, -.06, .56, .1) + box(.06, .12, w / 2 - .12, .56, .1) + `<path d="M${-w / 2} .82H${w / 2}"/>` + box(-w / 2 - .58, 0, -w / 2 - .1, .45, .04) + box(w / 2 + .1, 0, w / 2 + .58, .45, .04))   // the head at 0, two bedside tables
const robe = (x0, y0, x1, y1) => { const wide = x1 - x0 > y1 - y0, L = wide ? x1 - x0 : y1 - y0, k = Math.round(L / .6); return box(x0, y0, x1, y1, .02) + `<path d="${[...Array(k - 1)].map((_, i) => wide ? line(x0 + L * (i + 1) / k, y0, x0 + L * (i + 1) / k, y1) : line(x0, y0 + L * (i + 1) / k, x1, y0 + L * (i + 1) / k)).join('')}"/>` }
const wc = (x, y, d) => turn(x, y, d, box(-.2, 0, .2, .18, .04) + oval(0, .42, .18, .25))
const basin = (x, y, d, w = .8) => turn(x, y, d, box(-w / 2, 0, w / 2, .5, .03) + (w > 1.3 ? oval(-w / 4, .26, .24, .15) + oval(w / 4, .26, .24, .15) : oval(0, .26, .24, .15)))
const shower = (x0, y0, x1, y1) => box(x0, y0, x1, y1, .02) + `<path d="${line(x0, y0, x1, y1)}${line(x0, y1, x1, y0)}"/>`
const tub = (x, y, d) => turn(x, y, d, box(-.4, -.85, .4, .85, .38) + box(-.29, -.74, .29, .74, .28))
const tree = (x, y, r = .42) => oval(x, y, r) + `<path d="${[0, 1, 2, 3, 4, 5, 6].map(i => { const a = i * .9; return line(x, y, x + r * .86 * Math.cos(a), y + r * .86 * Math.sin(a)) }).join('')}"/>`
const lounger = (x, y, d) => turn(x, y, d, box(-.33, -.95, .33, .95, .08) + `<path d="M-.33 -.35H.33"/>`)
const table = (x, y, w, d, deg, seats) => turn(x, y, deg, box(-w / 2, -d / 2, w / 2, d / 2, .16)) + [...Array(seats)].map((_, i) => { const t = deg * Math.PI / 180, u = -w / 2 + w * (i + .5) / seats, f = (a, b) => [n2(x + a * Math.cos(t) - b * Math.sin(t)), n2(y + a * Math.sin(t) + b * Math.cos(t))]; return chair(...f(u, -d / 2 - .22), deg) + chair(...f(u, d / 2 + .22), deg + 180) }).join('')
const door = (x, y, a0, a1, r = .9) => { const A = a0 * Math.PI / 180, B = a1 * Math.PI / 180; return `<path d="M${n2(x + r * Math.cos(A))} ${n2(y + r * Math.sin(A))}A${r} ${r} 0 0 ${a1 > a0 ? 1 : 0} ${n2(x + r * Math.cos(B))} ${n2(y + r * Math.sin(B))}L${n2(x)} ${n2(y)}"/>` }   // hinge, the angle when closed, the angle when open

const ovalPath = (cx, cy, r0, r1, a0, a1) => { const P = (r, a) => `${n2(cx + r * Math.sin(a))} ${n2(cy + r * Math.cos(a))}`, d = Math.abs(a1 - a0) > Math.PI ? 1 : 0; return `<path d="M${P(r0, a0)}L${P(r1, a0)}A${r1} ${r1} 0 ${d} 0 ${P(r1, a1)}L${P(r0, a1)}A${r0} ${r0} 0 ${d} 1 ${P(r0, a0)}Z"/>` }   // a curved sofa
const stools = L => L.map(p => oval(...p, .2)).join(''), hobs = (x, y) => [[0, 0], [.27, 0], [0, .35], [.27, .35]].map(p => oval(n2(x + p[0]), n2(y + p[1]), .1)).join('')

// the great room, the kitchen, two bathrooms and the primary suite at one end of a floor: the same in the three-bedroom and the four-bedroom homes
const GREAT = {
  walls: [[7.19, 2.6, 10.4, 2.6], [11.7, 2.6, 15, 2.6], [11.7, 2.6, 11.7, 7.6], [10.4, 2.6, 10.4, 3.1], [10.4, 4, 10.4, 6.2], [10.4, 7.1, 10.4, 7.6], [7.19, 5.1, 10.4, 5.1], [7.19, 7.6, 10.4, 7.6], [11.7, 7.6, 26, 7.6], [15.6, 9.2, 17.4, 9.2], [15.6, 7.6, 15.6, 7.95], [15.6, 8.85, 15.6, 17], [18.3, 9.2, 18.3, 16], [18.2, 9.2, 18.3, 9.2]],
  doors: door(10.4, 3.1, 90, 180) + door(10.4, 7.1, -90, -180) + door(15.6, 7.95, 90, 0) + door(17.4, 9.2, 0, 90, .8),
  things: shower(7.35, 2.75, 8.35, 3.75) + wc(7.3, 4.45, -90) + basin(9.35, 5, 180) + shower(7.35, 5.25, 8.35, 6.25) + wc(7.3, 6.95, -90) + basin(9.35, 5.2, 0) +
    box(11.8, 2.75, 12.45, 7.45, .02) + oval(12.12, 4.1, .16, .24) + hobs(12, 5.4) + box(13.55, 3.3, 14.6, 6.9, .04) + stools([[14.98, 3.8], [14.98, 4.65], [14.98, 5.5], [14.98, 6.35]]) +
    table(17.7, 4.4, 3.2, 1.1, 90, 4) + box(20.3, .75, 24.9, 5, .1) + sofa(20.85, 2.7, -90, 3.2) + sofa(22.9, 5.2, 180, 2.2) + oval(22.8, 2.8, .62) + oval(23.5, 3.45, .32) + armchair(24.45, 1.9, 70) + box(21.6, .12, 24, .5, .02) + tree(19.9, 6.9) + tree(26, .75, .36) +
    basin(15.7, 12.2, -90, 1.5) + wc(15.7, 13.6, -90) + tub(17.75, 12.4, 0) + bed(18.45, 11, -90, 2) + robe(18.6, 7.7, 22.2, 8.3) + tree(24.7, 8.05, .3),
  out: lounger(28.7, 1.6, -84) + lounger(28.6, 3.4, -80) + tree(27, 8.7, .45) + armchair(23.4, 12.9, 140) + tree(18.9, 15.1, .42),
  bay: lounger(28, 2.9, 6) + lounger(27.4, 5.7, 16) + tree(25.4, 9.5, .42) + armchair(21.7, 13.1, 140) + tree(18.5, 14.9, .42),   // the terrace is a metre less deep on the bay side, so the beds lie along it
  names: [['Living', 22.5, 6.65], ['Dining', 17.7, 1.25], ['Kitchen', 13.3, 1.9], ['Primary', 22.15, 9.3], ['Bath', 17, 10.35], ['Terrace', 11.7, 16.8, 1]],
}
const sky = a => ({   // four bedrooms on a sky floor, 336 m2. a: 1 where the corridor to the bridge takes a metre of the home, 325 m2
  w: 26.5, fs: .97, view: [a - .5, -.6, 31 - a, 20], run: [0, 40 - a], close: `L${a} 5.6L7.19 5.6L7.19 0Z`,
  party: [[a, 5.6, a, 16.8], [a, 5.6, 1 + a * .8, 5.6], [2.15 + a * .8, 5.6, 7.19, 5.6], [7.19, 0, 7.19, 5.6], [7.19, 0, 27.1, 0]],
  walls: [...GREAT.walls, [7.19, 5.6, 7.19, 7.6], [a, 9.2, 3.7, 9.2], [4.6, 9.2, 5.7, 9.2], [6.6, 9.2, 10.9, 9.2], [11.8, 9.2, 15.6, 9.2], [5.2, 9.2, 5.2, 17], [10.4, 9.2, 10.4, 17]],
  doors: GREAT.doors + door(1 + a * .8, 5.6, 0, 90, 1.15) + door(4.6, 9.2, 180, 90) + door(5.7, 9.2, 0, 90) + door(10.9, 9.2, 0, 90),
  things: GREAT.things + robe(7.35, .12, 10.6, .72) + box(4, 5.75, 6.6, 6.2, .02) + tree(a + .7, 8.4) +
    bed(a + .15, 12.5, -90, 1.6) + robe(a + .15, 9.35, 3.4, 9.95) + box(4.5, 11.3, 5.05, 13, .02) + chair(4.25, 12.15, -90) + bed(5.35, 12.4, -90, 1.6) + robe(7.2, 9.35, 10.25, 9.95) + box(9.7, 11.3, 10.25, 13, .02) + chair(9.45, 12.15, -90) + bed(10.55, 12.2, -90, 1.6) + robe(12.4, 9.35, 15.45, 9.95) + box(14.9, 10.9, 15.45, 12.6, .02) + chair(14.65, 11.75, -90),
  out: tree(8.6, 17.4, .42) + armchair(3.4, 17.6, 175) + armchair(5, 17.55, 170) + tree(a + 1, 17.6, .42),
  names: [...GREAT.names, ['Hall', 5.1, 7.9], ['Bed 4', 2.6 + a / 2, 15], ['Bed 3', 7.8, 14.85], ['Bed 2', 13, 14.1]],
})
const LAYOUT = {
  end: {   // three bedrooms at one end of a floor, 258 m2
    w: 23.5, fs: .87, view: [6.5, -.7, 24.6, 19.9], run: [0, 32], close: 'L7.19 0Z',
    party: [[7.19, 0, 7.19, .45], [7.19, 1.6, 7.19, 16.6], [7.19, 0, 27.1, 0]],
    walls: [...GREAT.walls, [7.19, 9.2, 9.9, 9.2], [10.8, 9.2, 12, 9.2], [12.9, 9.2, 15.6, 9.2], [11.4, 9.2, 11.4, 17]],
    doors: GREAT.doors + door(7.19, 1.6, -90, 0, 1.15) + door(9.9, 9.2, 0, 90) + door(12.9, 9.2, 180, 90),
    things: GREAT.things + robe(8.6, 2, 10.3, 2.5) + bed(7.35, 12.4, -90, 1.6) + robe(7.35, 9.3, 9.7, 9.9) + box(10.75, 10.6, 11.3, 12.3, .02) + chair(10.5, 11.45, -90) + bed(11.55, 12.1, -90, 1.6) + robe(13.1, 9.3, 15.5, 9.9) + box(14.95, 10.6, 15.5, 12.3, .02) + chair(14.7, 11.45, -90),
    out: tree(8.6, 17.4, .4), names: [...GREAT.names, ['Bed 3', 9.35, 15.05], ['Bed 2', 13.45, 14.25]],
  },
  side: {   // two bedrooms on the long side of a floor, 156 m2
    w: 18, fs: .7, view: [-7.7, 5.1, 15.4, 14], run: [32, 48], close: 'L-7.19 5.6L7.19 5.6Z',
    party: [[-7.19, 5.6, -7.19, 16.6], [7.19, 5.6, 7.19, 16.6], [-7.19, 5.6, -.55, 5.6], [.6, 5.6, 7.19, 5.6]],
    walls: [[-3.5, 5.6, -3.5, 6], [-3.5, 6.9, -3.5, 11.3], [-3.5, 12.2, -3.5, 17], [3.5, 5.6, 3.5, 11], [3.5, 11.9, 3.5, 17], [-7.19, 9.4, -3.5, 9.4], [3.5, 9.4, 4.1, 9.4], [5, 9.4, 7.19, 9.4]],
    doors: door(-.55, 5.6, 0, 90, 1.15) + door(-3.5, 6, 90, 180) + door(-3.5, 11.3, 90, 180) + door(3.5, 11, 90, 0) + door(4.1, 9.4, 0, 90),
    things: box(-3.4, 7.2, -2.78, 11.1, .02) + oval(-3.1, 8.3, .16, .24) + hobs(-3.24, 9.7) + box(-1.75, 7.9, -.85, 10.7, .04) + stools([[-.5, 8.4], [-.5, 9.3], [-.5, 10.2]]) + table(2, 9.3, 2.3, .95, 90, 3) + box(-2.6, 12.2, 2.5, 15.2, .1) + box(-3.42, 12.6, -3.02, 14.8, .02) + sofa(1.7, 13.7, 90, 2.9) + oval(-.2, 13.7, .55) + oval(.35, 14.5, .28) + armchair(-1.6, 14.6, 215) + tree(2.95, 15.8, .36) + tree(-2.95, 15.8, .36) +
      bed(-7.05, 13.3, -90, 1.6) + robe(-7.05, 9.55, -4.3, 10.15) + bed(7.05, 13.3, 90, 1.8) + robe(5.2, 9.55, 7.05, 10.15) +
      shower(-7.05, 8, -5.8, 9.27) + wc(-7.05, 6.7, -90) + basin(-4.75, 9.3, 180, 1) + basin(3.62, 7.4, -90, 1.5) + wc(4.6, 5.72, 0) + tub(6.65, 6.65, 0) + shower(6, 8.2, 7.05, 9.27),
    out: lounger(-3.6, 17.55, 92) + tree(-6.3, 17.35, .4) + armchair(3.3, 17.55, 160) + oval(4.1, 17.5, .25) + armchair(4.9, 17.45, 200) + tree(6.5, 17.35, .4),
    names: [['Living', -.1, 15.65], ['Kitchen', -2, 6.5], ['Dining', 2.05, 7.35], ['Bed 2', -5.35, 15.3], ['Primary', 5.35, 15.3], ['Bath', -5.35, 6.7], ['Bath', 5.2, 8.35], ['Terrace', .4, 17.55, 1]],
  },
  sky: sky(0), skyNarrow: sky(1),
  pent: {   // half the top floor, 474 m2 inside the glass
    w: 28.5, fs: 1.56, view: [-29.9, -.6, 61, 20], pent: true,
    party: [[5.2, 0, 22.4, 0], [-22.4, 0, -5.2, 0], [5.05, 4.25, 5.05, 9.1]],
    walls: [[1.64, 4.66, 1.64, 14], [-4.3, 4.66, -4.3, 14], [-10.26, 4.55, -10.26, 14], [-10.26, .1, -10.26, 3.25], [-3, 4.66, 1.64, 4.66], [-8.9, 4.66, -4.3, 4.66], [-3, 5.6, -3, 7.56], [-8.9, 5.6, -8.9, 7.56], [-3, 7.56, 1.64, 7.56], [-8.9, 7.56, -4.3, 7.56], [-14, 2, -14, 8.4]],
    doors: door(5.05, 3.25, 90, 0, 1),
    things: `<ellipse cx="15" cy="4.1" rx="3.7" ry="3.3"/>` + ovalPath(15, 2.1, 2.44, 3.48, -1.03, 1.03) + ovalPath(15, 2.1, 2.44, 3.12, -1.03, 1.03) + oval(14.7, 3.1, .55) + oval(15.6, 3.4, .38) + armchair(11.85, 2.5, -49) + armchair(18.15, 2.5, 49) + box(11.8, .15, 18.2, .66, .02) +
      box(5.2, 4.25, 5.9, 9.1, .02) + box(7.7, 3.9, 8.9, 7.9, .04) + stools([[9.35, 4.5], [9.35, 5.45], [9.35, 6.4], [9.35, 7.35]]) + table(9, 10.75, 3.5, 1.2, 0, 4) + chair(6.95, 10.75, -90) + chair(11.05, 10.75, 90) + box(2.35, 4.7, 4.1, 8.6, .02) + tree(3.3, 12.3) +
      [[-2.95, 1.58], [-8.85, -4.36]].map(([a, b]) => bed((a + b) / 2 - .35, 7.64, 0, 1.8) + robe(b - .62, 8.95, b, 11.95) + basin(a + 1.4, 4.75, 0, 2.2) + shower(b - 1.5, 4.76, b - .02, 7.36) + wc(a + .55, 7.46, 180)).join('') +
      robe(-10.1, .15, -5.3, .5) + box(-8.8, 1.6, -6.8, 2.4, .03) + chair(-7.8, 1.25, 0) + `<ellipse cx="-17.2" cy="5.2" rx="3.8" ry="3.4"/>` + bed(-14.15, 5.2, 90, 2.4) + box(-17.35, 4.3, -16.9, 6.1, .1) + armchair(-19.7, 3.85, -125) + armchair(-19.7, 6.55, -55) + oval(-20.1, 5.2, .3) + tree(-18.1, 8.3) +
      robe(-13.42, .16, -10.42, .76) + box(-13, 2.05, -11.4, 2.5, .1) + basin(-13.92, 6.7, -90, 3) + shower(-11.87, 4.75, -10.36, 7.36) + oval(-12.2, 9.75, 1.6, 1.15) + oval(-12.2, 9.75, 1.05, .49) + wc(-10.36, 8.5, 90) + tree(-10.95, 11.4, .36),
    out: lounger(20.8, 8.2, -65) + lounger(19.2, 10.1, -56) + lounger(-24.9, 3.4, 96) + lounger(-24.6, 5.6, 104) + oval(6, 15.9, .68) + oval(6, 15.9, .5) + sofa(3.2, 15, -90, 1.5) + sofa(8.2, 16.9, 90, 1.5) + sofa(-9, 15.4, 0, 1.6) + sofa(-19, 12.6, 34, 1.6) + [[10.2, 16.3], [13.3, 13.7], [-.5, 16.6], [-6, 16.4], [-13.5, 14.9], [-22.6, 9.6]].map(p => tree(...p, .55)).join(''),
    names: [['Living', 14.9, 8.6], ['Kitchen', 8.1, 2], ['Dining', 9.2, 8.6], ['Bed 3', -1.4, 11.9], ['Bed 2', -7.35, 11.7], ['Primary', -17.8, 1.15], ['Pool', 0, 0, 1], ['Terrace', -3.2, 15, 1]],
  },
  bridge: {   // the top floor of the bridge, 560 m2; the way in from the north tower's lifts is at the top
    w: 24, fs: 1.16, view: [-8.7, -16.6, 21.4, 35.6], bridge: true,
    party: [[-6.7, -16.1, 10.7, -16.1], [-6.7, 16.1, -1, 16.1], [1, 16.1, 10.7, 16.1], [-6.7, 7.3, -1.1, 7.3], [1.1, 7.3, 10.7, 7.3], [-6.7, -7.3, .4, -7.3], [2.35, -7.3, 10.7, -7.3], [-1, 16.1, -1, 19], [1, 16.1, 1, 19]],
    walls: [[-1.75, 7.3, -1.75, 11], [-1.75, 11.9, -1.75, 16.1], [1.75, 7.3, 1.75, 11], [1.75, 11.9, 1.75, 16.1], [-6.7, 10.2, -3.2, 10.2], [3.1, 10.2, 6.9, 10.2], [6.9, 7.3, 6.9, 10.2], [2, -14.6, 2, -9.5]],
    doors: door(-1.75, 11, 90, 180) + door(1.75, 11, 90, 0),
    things: shower(-6.6, 7.42, -5.1, 8.8) + basin(-4.75, 10.1, 180, 2) + wc(-2.5, 7.42, 0) + shower(5.3, 7.42, 6.8, 8.8) + basin(4.95, 10.1, 180, 2.4) + wc(2.45, 7.42, 0) +
      bed(-1.85, 13.4, 90, 2) + box(-4.85, 12.5, -4.4, 14.3, .1) + robe(-6.2, 15.45, -2.4, 16) + armchair(-5.9, 14.4, 215) + bed(1.85, 13.4, -90, 2) + box(4.4, 12.5, 4.85, 14.3, .1) + robe(2.6, 15.45, 6.4, 16) + armchair(9.1, 12.3, 60) + armchair(9.1, 14.6, 110) + oval(9.5, 13.45, .28) + box(7.5, 8.2, 9.9, 8.9, .03) + chair(8.6, 9.3, 180) + tree(9.9, 15.4) +
      oval(-3.45, -1.28, 1.1) + [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const t = (i + .5) * Math.PI / 4; return chair(n2(-3.45 + 1.36 * Math.cos(t)), n2(-1.28 + 1.36 * Math.sin(t)), n2(t * 180 / Math.PI + 90)) }).join('') + box(-6.3, 2.4, -4.5, 5.35, .1) + box(-6.15, 4.6, -4.65, 5.2, .1) + oval(-4.1, 3.15, .2) + tree(-5.8, 1.15) +
      box(3.63, -6.15, 9.44, -1.93, .02) + sofa(6.58, -1.74, 180, 3.98) + box(7.43, -3.54, 8.52, -2.22, .1) + box(4.96, -1.1, 8.26, -.8, .02) + oval(6.07, -3.67, .55) + oval(6.98, -4.33, .36) + oval(7.36, -3.83, .24) + armchair(3.85, -4.87, -90) + armchair(3.85, -3.3, -90) + box(3.4, 4.15, 9.37, 5.45, .03) + stools([[4, 3.68], [5.15, 3.68], [6.3, 3.68], [7.45, 3.68], [8.6, 3.68]]) + box(2, 6.55, 10.2, 7.2, .02) + hobs(6.5, 6.7) + robe(-6.5, -7.2, .2, -6.75) + robe(2.9, -7.2, 4.8, -6.75) + box(5, -7.2, 9.54, -6.7, .02) + tree(9.9, 1.9) + tree(9.95, -6.1, .36) +
      box(2.5, -14.3, 6.9, -9.25, .02) + bed(2.12, -11.95, -90, 2.3) + box(4.8, -12.85, 5.25, -11.05, .1) + robe(2.3, -16, 9.9, -15.45) + armchair(8.4, -13.4, 55) + oval(9, -12.4, .25) + tree(9.9, -8.4) + basin(1.9, -12, 90, 3.2) + oval(-4.7, -11.9, .85, 1.4) + oval(-4.7, -11.9, .48, 1) + box(-3.2, -12.95, -1.2, -10.55, .02) + shower(-6.6, -16, -4.4, -14) + tree(-5.9, -8.4),
    out: chair(11.35, 2.35, 0) + oval(11.35, 3.02, .28) + chair(11.35, 3.7, 180), names: [['Hall', 0, 12.6], ['Living', 6.4, .9], ['Dining', -3.4, 1.15], ['Kitchen', 6.3, 5.95], ['Library', -2.9, -5.7], ['Primary', 5.4, -8.35], ['Bath', -3.6, -9.3], ['Bed 2', -4.6, 11], ['Bed 3', 7.4, 11]],
  },
}
// which layout a home has and which way it is mirrored. kind, n, cor: the same three that the small plan on the card takes
export function layoutOf(kind, n, cor = 0) {
  if (n === 'BR') return ['bridge', 1, 1]
  if (kind === 'P') return ['pent', 1, n === 1 ? 1 : -1]
  const north = n === '01' || n === '03' || n === '05'
  if (kind === 'S') return [cor && (cor > 0) === north ? 'skyNarrow' : 'sky', n < '03' ? 1 : -1, north ? 1 : -1]
  if (n === '03' || n === '04') return ['side', 1, north ? 1 : -1]
  return ['end', n < '03' ? 1 : -1, north ? 1 : -1]
}
export function homeplan(M, kind, n, cor) {
  const [name, sx, sy] = layoutOf(kind, n, cor), P = LAYOUT[name], id = 'hp-' + name, path = Q => Q.map((p, i) => (i ? 'L' : 'M') + n2(p[0]) + ' ' + n2(p[1])).join(''), rect = (x0, y0, x1, y1) => `M${x0} ${y0}H${x1}V${y1}H${x0}Z`
  const bay = sx < 0; let floor, terr, glass, more = '', names = P.names
  if (P.bridge) { floor = rect(-6.7, -16.1, 10.7, 16.1) + rect(-1, 16.1, 1, 19); terr = rect(-8, -16.1, -6.7, 16.1) + rect(10.7, -16.1, 12, 16.1); glass = 'M-6.7 -16.1V16.1M10.7 -16.1V16.1' }
  else if (P.pent) {
    const G = [...Array(121)].map((_, i) => { const t = Math.PI * i / 120, c = Math.cos(t); return [22.4 * Math.sign(c) * Math.abs(c) ** .8, 13.4 * Math.sin(t) ** .8] }), E = M.E.slice(0, 81), k = [...Array(23)].map((_, i) => i + 1)
    const off = (i, from, d) => { const g = M.G[i], e = M.E[i], l = Math.hypot(e[0] - g[0], e[1] - g[1]), b = from === 'G' ? g : e; return [b[0] + (e[0] - g[0]) / l * d, b[1] + (e[1] - g[1]) / l * d] }, A = k.map(i => off(i, 'G', -1.2)), B = k.map(i => off(i, 'E', -.5))
    glass = path(G); floor = glass + 'Z'; terr = path(E) + 'Z'; more = `<path class="pool" d="${path([...A, ...B.reverse()])}Z"/>`; const mid = [off(10, 'G', -1.2), off(10, 'E', -.5)]; names = names.map(q => q[0] === 'Pool' ? ['Pool', (mid[0][0] + mid[1][0]) / 2, (mid[0][1] + mid[1][1]) / 2, 2] : q)
  } else { const run = L => { const r = []; for (let i = P.run[0]; i <= P.run[1]; i++) r.push(L[i]); return r }, G = run(M.G), E = bay ? run(M.E.slice(0, 81).reverse()).map(q => [-q[0], q[1]]) : run(M.E); glass = path(G); floor = glass + P.close; terr = path([...E, ...G.slice().reverse()]) + 'Z' }
  const core = P.pent ? `<path class="core" d="${rect(-5.2, 0, 5.2, 3.2)}"/><path class="lift" d="${[[1.95, 3], [3.6, 4.65]].map(([a, b]) => rect(a, 1.5, b, 3.2) + line(a, 1.5, b, 3.2) + line(a, 3.2, b, 1.5)).join('')}"/>` : ''
  const [vx, vy, vw, vh] = P.view, X = sx > 0 ? vx : -vx - vw, Y = sy > 0 ? -vy - vh : vy
  return `<svg viewBox="${n2(X)} ${n2(Y)} ${vw} ${vh}" style="width:min(${P.w}vw,${n2(46 * vw / vh)}vh)" aria-hidden="true"><defs><clipPath id="${id}"><path d="${floor}"/></clipPath></defs><g transform="scale(${sx} ${-sy})"><path class="terr" d="${terr}"/>${more}<g class="out">${P.out}${P.pent || P.bridge || name === 'side' ? '' : bay ? GREAT.bay : GREAT.out}</g><path class="floor" d="${floor}"/><g clip-path="url(#${id})"><g class="things">${P.things}</g><path class="wall" d="${P.walls.map(w => line(...w)).join('')}"/></g>${core}<g class="doors">${P.doors}</g><path class="glass" d="${glass}"/><path class="party" d="${P.party.map(w => line(...w)).join('')}"/></g>` +
    names.map(([t, x, y, o]) => `<text${o ? ` class="o${o}"` : ''} x="${n2(sx * x)}" y="${n2(-sy * y + P.fs * .35)}" font-size="${P.fs}">${t}</text>`).join('') + '</svg>'
}
