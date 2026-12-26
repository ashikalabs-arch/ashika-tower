// Unpacks pictures away from the page, so that a turn never waits for it, and hands them over as plain points. Safari takes several times longer to give a picture to the graphics chip than to give it plain points.
// A picture goes over the way a JPEG keeps it: its brightness at full size (y) and its colour at half size (c), which is less than half of what red, green and blue would take.
const RAW = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }, boards = {}
async function points(blob) {
  const m = await createImageBitmap(blob, RAW), w = m.width, h = m.height, x = boards[w + 'x' + h] ??= new OffscreenCanvas(w, h).getContext('2d', { willReadFrequently: true })
  x.globalCompositeOperation = 'copy'; x.drawImage(m, 0, 0); m.close(); return { w, h, p: x.getImageData(0, 0, w, h).data }
}
const only = (a, n) => { const { w, h, p } = a, o = new Uint8Array(w * h * n); for (let i = 0, k = 0; k < o.length; i += 4) { o[k++] = p[i]; if (n > 1) o[k++] = p[i + 1] } return o }
function split({ w, h, p }) {
  const y = new Uint8Array(w * h), c = new Uint8Array(w * h / 2), row = w * 4; let n = 0
  for (let j = 0; j < h; j += 2) for (let i = 0; i < w; i += 2) {
    let a = (j * w + i) * 4, k = j * w + i, r = 0, g = 0, b = 0
    for (const [q, t] of [[a, k], [a + 4, k + 1], [a + row, k + w], [a + row + 4, k + w + 1]]) { const R = p[q], G = p[q + 1], B = p[q + 2]; r += R; g += G; b += B; y[t] = (19595 * R + 38470 * G + 7471 * B + 32768) >> 16 }
    c[n++] = Math.min(255, (-11058 * r - 21710 * g + 32768 * b) / 262144 + 128.5); c[n++] = Math.min(255, (32768 * r - 27439 * g - 5329 * b) / 262144 + 128.5)
  }
  return { w, h, y, c }
}
onmessage = async ({ data: { id, pic, dep, sea, map, mask, strips } }) => {
  try {
    if (map) { const o = only(await points(map), 2); postMessage({ id, o }, [o.buffer]); return }   // a distance map alone
    if (mask) { const m = await points(mask), o = only(m, 1); postMessage({ id, o: { w: m.w, h: m.h, m: o } }, [o.buffer]); return }   // where the sea is, alone
    if (strips) {   // a very large picture, a strip at a time
      const m = await createImageBitmap(pic, RAW), w = m.width, h = m.height, x = boards['strip' + w] ??= new OffscreenCanvas(w, strips).getContext('2d', { willReadFrequently: true }); x.globalCompositeOperation = 'copy'
      for (let row = 0; row < h; row += strips) { const rows = Math.min(strips, h - row); x.drawImage(m, 0, row, w, rows, 0, 0, w, rows); const { y, c } = split({ w, h: rows, p: x.getImageData(0, 0, w, rows).data }); postMessage({ id, strip: { w, h, row, rows, y, c } }, [y.buffer, c.buffer]) }
      m.close(); postMessage({ id, o: { w, h } }); return
    }
    const o = split(await points(pic)), move = [o.y.buffer, o.c.buffer]
    if (dep) { const d = await points(dep), m = await points(sea); o.d = only(d, 2); o.m = only(m, 1); o.dw = d.w; o.dh = d.h; o.mw = m.w; o.mh = m.h; move.push(o.d.buffer, o.m.buffer) }
    postMessage({ id, o }, move)
  } catch (e) { postMessage({ id, bad: String(e) }) }
}
