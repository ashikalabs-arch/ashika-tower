// The cameras of the pictures on the way into the lobby, taken from the page's own path (src/into.js), so that the pictures lie exactly on it.
// Used by render.mjs. By hand: node door_cams.mjs <site folder> > cams.json, then film.py with CAMLIST=cams.json ... door:0:17 1920 48
import fs from 'fs'
import path from 'path'
import { pathToFileURL } from 'url'
const site = path.resolve(process.argv[2]), { way, STEEP, doorCams } = await import(pathToFileURL(path.join(site, 'src/into.js')).href), read = f => JSON.parse(fs.readFileSync(path.join(site, f)))
const p = read('public/pano/panos.json').find(q => q.apt === 'lb')
console.log(JSON.stringify(doorCams(way(read('public/sea/cams.json').ring[60], STEEP.lb, p.at, p.yaw, p.pitch, Math.tan(p.fov * Math.PI / 360))).map(c => c.map(v => +v.toFixed(5)))))
