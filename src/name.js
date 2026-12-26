// The name. Letters in the geometry of the Ashika wordmark, 100 units tall, drawn as lines so their weight can change with their size.
// The H is the building: two towers, the north one taller, joined high up by the bridge.
const f = n => +n.toFixed(2)
const L = {   // each letter: how wide it is, and its lines for a weight w
  A: [90, w => `M5.5 104L45 -3L84.5 104M17.5 ${f(74 - w / 2)}H72.5`],
  S: [60, w => { const h = w / 2, a = f((48 - h) / 2), b = f((52 - h) / 2); return `M59.75 ${h}H27.25A${a} ${a} 0 0 0 27.25 48H33.75A${b} ${b} 0 0 1 33.75 ${100 - h}H3.25` }],
  H: [74, w => { const h = w / 2; return `M${h} 6V100M${74 - h} -14V100M${h} 31H${74 - h}` }],
  I: [13, w => `M${w / 2} 0V100`],
  K: [76, w => `M${w / 2} 0V100M71 -4.6L${w / 2} 59.5M28.5 41L70.7 104`],
  T: [70, w => `M0 ${w / 2}H70M35 0V100`],
  O: [100, w => `M50 ${w / 2}a${50 - w / 2} ${50 - w / 2} 0 1 0 .01 0Z`],
  W: [130, w => `M5 -4L36.5 104L65 -4L93.5 104L125 -4`],
  E: [54, w => { const h = w / 2; return `M54 ${h}H${h}V${100 - h}H54M${h} 48H50` }],
  R: [66, w => { const h = w / 2, r = f((54 - w) / 2); return `M${h} 100V${h}H36A${r} ${r} 0 0 1 36 ${54 - h}H${h}M33 50L60 104` }],
}
let uid = 0
function letter(c, w) { const id = 'n' + uid++; return c === 'H' ? `<path d="${L.H[1](w)}" fill="none" stroke="currentColor" stroke-width="${w}"/>` : `<clipPath id="${id}"><rect x="-20" width="${L[c][0] + 40}" height="100"/></clipPath><path clip-path="url(#${id})" d="${L[c][1](w)}" fill="none" stroke="currentColor" stroke-width="${w}" stroke-miterlimit="20"/>` }
const TIGHT = { KA: -12, TO: -8, OW: -6 }   // pairs that need less room between them
const SYMBOL = 'M8 8H82V82H8ZM174 91H248V165H174ZM91 174H165V248H91Z', PEARL = '#ffeada,#feddda,#fcd0e3,#decff6,#b9d3f5,#b4e5ef,#c5f0df'.split(',')   // the three squares of Ashika Lab in their pearl, from the logo kit
export function logo(text, w = 13, gap = 22) {   // the kit's horizontal logo: the name sits on the middle row of the squares and is as tall as one square
  let x = 0, out = ''; [...text].forEach((c, i) => { if (c === ' ') { x += 34; return } const iw = c === 'I' ? w : L[c][0]; out += `<g transform="translate(${f(x)} 0)">${letter(c, w)}</g>`; x += iw + gap + (TIGHT[c + text[i + 1]] || 0) }); x -= gap
  return `<svg viewBox="8 8 ${f(286 + x * .74)} 240" role="img" aria-label="Ashika Tower"><linearGradient id="pearl" x1="0" y1="0" x2="0" y2="1">${PEARL.map((c, i) => `<stop offset="${f(i / 6)}" stop-color="${c}"/>`).join('')}</linearGradient><path fill="url(#pearl)" d="${SYMBOL}"/><g transform="translate(294 91) scale(.74)">${out}</g></svg>`
}
