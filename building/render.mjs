// Makes the pictures of the site in Blender.   npm run render             lists the jobs
//                                              npm run render -- <job>    runs one
// It works on Mac, Windows and Linux. Blender is looked for in its usual places; if it is somewhere else, put its full path in the environment variable BLENDER.
// Long jobs can be stopped (Ctrl+C) and started again: finished pictures wait in building/renders/new, and only the missing ones are made. They go into the site together, when the last one is done.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { spawn, execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.dirname(HERE), PUBLIC = path.join(ROOT, 'public'), RENDERS = path.join(HERE, 'renders'), NEW = path.join(RENDERS, 'new')
const args = process.argv.slice(2), quick = args.includes('--quick'), [job, ...rest] = args.filter(a => !a.startsWith('--')), n3 = i => String(i).padStart(3, '0'), dir = d => { fs.mkdirSync(d, { recursive: true }); return d }
const stop = text => { console.error('\n' + text + '\n'); process.exit(1) }

// every sequence of pictures the site plays: its folder, the name of its camera move (film.py), how many pictures, and the nearest distance its maps have to tell apart
const SEQ = { ring: ['ring', 120, 120], arrive: ['arrive', 72, 120], fly_ph: ['fly', 39, 12], rise_ph: ['rise', 28, 12], rise_rs: ['riser', 76, 12] }
const ROOMS = [...['living', 'kitchen', 'dining', 'hall', 'terrace', 'guest', 'bath', 'bedroom'].flatMap(k => [`ph_${k}`, `pn_${k}`]), ...['living', 'library', 'kitchen', 'bedroom', 'bath', 'guest', 'hall', 'lifts'].map(k => `rs_${k}`), 'lb_lobby']

const JOBS = {
  test: ['one small picture of the towers, to see that everything works. About a minute', test],
  look: ['look <home>   a small all-round picture from the middle of every window of a home, to choose where to stand', look],
  home: ['home <home>   the rooms of a home in my-homes.json', home],
  rooms: ['rooms <names, or all>   the all-round pictures of the homes that are already there: ' + ROOMS.join(' '), rooms],
  above: ['the open homes seen from above', above],
  ring: ['the turn round the towers, 120 pictures', () => sequence('ring')],
  arrive: ['the opening, 72 pictures', () => sequence('arrive')],
  flights: ['the flights to the penthouses and to the bridge residence, 143 pictures', async () => { for (const s of ['fly_ph', 'rise_ph', 'rise_rs']) await sequence(s) }],
  door: ['the way into the lobby, 17 pictures', door],
  cams: ['only the list of cameras, after a change in film.py', cams],
  all: ['everything above, in the right order. A night of work for the computer', async () => { await cams(); await sequence('ring'); await sequence('arrive'); for (const s of ['fly_ph', 'rise_ph', 'rise_rs']) await sequence(s); await above(); await rooms(['all']); await door() }],
  check: ['looks for furniture of yours that cuts into a wall, glass or another piece (check all: in the homes that were already there)', check],
}

// ---------- Blender ----------
function findBlender() {
  const L = [process.env.BLENDER, '/Applications/Blender.app/Contents/MacOS/Blender', path.join(os.homedir(), 'Applications/Blender.app/Contents/MacOS/Blender')]
  for (const base of [process.env.ProgramFiles, 'C:\\Program Files'].filter(Boolean)) { const d = path.join(base, 'Blender Foundation'); if (fs.existsSync(d)) L.push(...fs.readdirSync(d).sort((a, b) => b.localeCompare(a, undefined, { numeric: true })).map(v => path.join(d, v, 'blender.exe'))) }
  for (const d of (process.env.PATH || '').split(path.delimiter)) L.push(path.join(d, os.platform() === 'win32' ? 'blender.exe' : 'blender'))
  const b = L.find(p => p && fs.existsSync(p)); if (!b) stop('Blender was not found. Install it from blender.org (it is free), or put its full path in the environment variable BLENDER.')
  const v = execFileSync(b, ['--version'], { encoding: 'utf8' }).match(/Blender (\d+)\.(\d+)/); if (!v || +v[1] < 5) stop(`This needs Blender 5.1 or newer. Found ${v ? v[0] : 'an unknown version'} at ${b}.`)
  return b
}
let blender = null
function run(script, blend, given, env, onLine) {   // -> everything Blender said
  blender ??= findBlender(); dir(RENDERS)
  return new Promise((yes, no) => {
    const p = spawn(blender, ['-b', '--factory-startup', ...(blend ? [blend] : []), '-P', script, '--', ...given.map(String)], { cwd: HERE, env: { ...process.env, ...env } }); let all = '', part = ''
    try { os.setPriority(p.pid, 10) } catch {}   // the computer stays usable meanwhile
    const take = d => { all += d; part += d; const L = part.split(/\r?\n/); part = L.pop(); for (const l of L) { const bad = onLine(l); if (typeof bad === 'string') { p.kill(); stop(bad) } } }; p.stdout.on('data', take); p.stderr.on('data', take); p.on('error', no)
    p.on('close', code => { fs.appendFileSync(path.join(RENDERS, 'log.txt'), all); if (code || /Traceback|Error: Python/.test(all)) no(new Error(all.split('\n').slice(-25).join('\n') + '\nThe whole report is in building/renders/log.txt')); else yes(all) })
  })
}
const clock = s => s > 5400 ? (s / 3600).toFixed(1) + ' hours' : s > 90 ? Math.round(s / 60) + ' minutes' : Math.round(s) + ' seconds'
// one round of pictures. camera: see film.py. out: where they go, with the beginning of their names. count: how many to expect
async function shoot(what, camera, width, samples, out, env = {}, count = 1) {
  let done = 0, t = 0, begin = Date.now(), told = 0; const say = s => process.stdout.isTTY ? process.stdout.write(`\r\x1b[K  ${s}`) : console.log('  ' + s); say(`${what}: building the scene`)
  const all = await run('build_tower.py', 'room.blend', [camera, width, samples, out, .75], env, l => {
    const no = l.match(/^NO SUCH (HOME|WINDOW) (\S+)(?: (\S+) of (\d+))?/), asked = no && env.NAMES?.split(',').some(k => k.startsWith(no[2] + '_'))   // a mistake in the home that is being made stops the work; one in another home is only told
    if (no) { const text = no[1] === 'HOME' ? `my-homes.json: there is no home ${no[2]} in the towers. Take the number from its card in the site.` : `my-homes.json: ${no[2]} has ${no[4]} windows, and a room stands at window ${no[3]}.`; if (asked) return text; console.log('\n  ' + text) }
    if (/^RENDERS ON the processor/.test(l)) console.log('\n  ' + l)
    if (l.startsWith('T scene')) { t = Date.now(); say(`${what}: rendering${count > 1 ? ` ${count} pictures` : ''}`) }
    const at = l.startsWith('AT ') && l.match(/Sample (\d+)\/(\d+)/), part = at && l.match(/Rendered (\d+)\/(\d+) Tiles/)
    if (at && (process.stdout.isTTY || Date.now() - told > 3e4)) { told = Date.now(); const k = part ? (+part[1] + at[1] / at[2]) / part[2] : at[1] / at[2]; say(`${what}: ${count > 1 ? `picture ${done + 1} of ${count}, ` : 'rendering, '}${Math.min(99, Math.round(k * 100))}%`) }
    if (l.includes('Saved: ')) { done++; if (done < count) say(`${what}: ${done} of ${count}, about ${clock((Date.now() - t) / 1000 / done * (count - done))} left`) }
  }); say(`${what}: done in ${clock((Date.now() - begin) / 1000)}`); if (process.stdout.isTTY) console.log(); return all
}
const whole = f => { try { const n = fs.statSync(f).size, b = Buffer.alloc(8), d = fs.openSync(f, 'r'); fs.readSync(d, b, 0, 8, Math.max(0, n - 8)); fs.closeSync(d); return n > 200 && (f.endsWith('.jpg') ? b[6] === 0xff && b[7] === 0xd9 : b.includes('IEND')) } catch { return false } }   // not one that was cut off half way
async function several(what, camera, names, ext, width, samples, folder, env = {}, batch = 24, pick = L => ({ ONLY: L.map(k => k.i).join(',') })) {   // only the pictures that are not there yet
  dir(folder); const file = k => path.join(folder, k.name + ext), all = names.map((name, i) => ({ name, i })); let miss = all.filter(k => !whole(file(k))); if (miss.length < all.length) console.log(`  ${what}: ${all.length - miss.length} of ${all.length} are there already`)
  while (miss.length) { const L = miss.slice(0, batch); await shoot(`${what}${all.length > batch ? `, ${all.length - miss.length + 1} to ${all.length - miss.length + L.length} of ${all.length}` : ''}`, camera, width, samples, folder + path.sep, { ...env, ...pick(L) }, L.length); const bad = L.filter(k => !whole(file(k))); if (bad.length) stop(`Not made: ${bad.map(k => k.name).join(', ')}. See building/renders/log.txt`); miss = miss.slice(batch) }
}
const maps = (...a) => run('maps.py', null, a, {}, () => {})
const move = (from, to) => { dir(path.dirname(to)); fs.copyFileSync(from, to) }
const into = (folder, to, ext) => { for (const f of fs.readdirSync(folder)) if (f.endsWith(ext)) move(path.join(folder, f), path.join(PUBLIC, to, f)) }
const tidy = d => fs.rmSync(d, { recursive: true, force: true })   // the waiting room of a job, once its pictures are in the site
const Q = quick ? { w: w => Math.round(w / 4), s: 8, base: path.join(RENDERS, 'quick') } : { w: w => w, s: null, base: NEW }, quickly = d => console.log(`\n  A quick look only: ${d}\n  Nothing in the site was changed.`)

// ---------- jobs ----------
async function test() { const f = path.join(RENDERS, 'test'); await shoot('A test picture', 'ring:0:1', 960, 24, f + '-', { META: path.join(RENDERS, 'test-meta.json') }); console.log(`\n  It works. The picture: ${f}-000.jpg`) }
function myHomes() {   // the homes in my-homes.json, or a plain word about the mistake in it
  const text = fs.readFileSync(path.join(ROOT, 'my-homes.json'), 'utf8'); let m
  try { m = JSON.parse(text) } catch (e) { const at = e.message.match(/position (\d+)/), n = at ? text.slice(0, +at[1]).trimEnd().split('\n').length : text.trimEnd().split('\n').length; stop(`my-homes.json cannot be read. The mistake is at line ${n}, or right after it:\n\n    ${text.split('\n')[n - 1].trim()}\n\nMost often a comma is missing between two lines, or there is one too many before a bracket. Compare it with the example in docs/ADD-A-HOME.md.`) }
  if (!Array.isArray(m?.homes)) stop('my-homes.json has to begin with { "homes": [ and end with ] }. Compare it with the example in docs/ADD-A-HOME.md.'); return m.homes
}
const HOME = /^[NS]\.\d\d\.0[1-6]$/, homeName = () => { const h = (rest[0] || '').toUpperCase(); if (!HOME.test(h)) stop('Which home? Its number stands on its card in the site, for example N.30.01'); return h }
async function look() {
  const h = homeName(), all = await shoot(`Home ${h}`, 'pano:0:0', 1536, 24, path.join(dir(RENDERS), 'look_'), { WINDOWS: h }, 1).catch(e => stop(/KeyError: '[NS]\./.test(e.message) ? `There is no home ${h}. Take the number from its card in the site.` : e.message)), n = (all.match(/Saved: /g) || []).length
  console.log(`\n  ${n} pictures in building/renders: look_${h}_window-1.jpg to window-${n}. Window 1 is the leftmost when you look out.\n`); for (const l of all.match(/^SPACE .*$/gm) || []) console.log('  ' + l.slice(6))
}
async function home() {
  const h = homeName(), mine = myHomes().find(q => q.home === h); if (!mine) stop(`${h} is not in my-homes.json yet.`)
  const R = (mine.rooms || []).filter(r => r.window); if (!R.length) stop(`None of the rooms of ${h} says at which window one stands.`); const only = rest.slice(1), odd = only.filter(k => !R.some(r => r.key === k)); if (odd.length) stop(`${h} has no room "${odd[0]}" in my-homes.json. Its rooms are: ${R.map(r => r.key).join(', ')}.`); const L = R.filter(r => !only.length || only.includes(r.key)).map(r => `${h}_${r.key}`), W = quick ? 2048 : 8192
  const d = path.join(NEW, `home-${W}`), pick = L => ({ NAMES: L.map(k => k.name).join(',') }); tidy(d); await several(`Home ${h}`, 'pano:0:0', L, '.jpg', W, 16, d, {}, 4, pick); await several('Where the water is', 'pano:0:0', L, '.png', 2048, 8, path.join(d, 'sea'), { MASK: '1' }, 25, pick)
  into(d, 'pano', '.jpg'); into(path.join(d, 'sea'), 'sea/pano', '.png'); tidy(d); console.log(`\n  In the site: ${h}.${quick ? ' These are quick ones, soft on a large screen; without --quick they are made in full.' : ''}`)
}
async function rooms(names = rest) {
  const L = names[0] === 'all' ? ROOMS : names, bad = L.filter(n => !ROOMS.includes(n)); if (!L.length || bad.length) stop(`Which rooms? ${bad.length ? bad.join(', ') + ' is not one of them. ' : ''}These are there: ${ROOMS.join(' ')}`)
  const d = path.join(Q.base, 'rooms'), pick = L => ({ NAMES: L.map(k => k.name).join(',') }); await several('Rooms', 'pano:0:0', L, '.jpg', Q.w(8192), Q.s ?? 16, d, {}, 4, pick); if (quick) return quickly(d)
  await several('Where the water is', 'pano:0:0', L, '.png', 2048, 8, path.join(d, 'sea'), { MASK: '1' }, 25, pick); await several('Distances', 'pano:0:0', L, '.png', 2048, 1, path.join(d, 'far', 'pano'), { DEPTH: '1', NEAR: '.5' }, 25, pick)
  await maps('into', path.join(d, 'far'), path.join(d, 'depth')); into(d, 'pano', '.jpg'); into(path.join(d, 'sea'), 'sea/pano', '.png'); into(path.join(d, 'depth', 'pano'), 'depth/pano', '.png'); tidy(d); console.log('\n  In the site.')
}
async function above() {
  const d = path.join(Q.base, 'above'), P = [['ph', 'top', { LIT: 'S' }], ['pn', 'top', { LIT: 'N' }], ['rs', 'topr', {}]]
  for (const [k, cam, env] of P) await several(`From above, ${k}`, cam + ':0:1', [k], '.jpg', Q.w(2880), Q.s ?? 56, d, env); await several('The sky pool from above', 'riser:0:1', ['075'], '.jpg', Q.w(2880), Q.s ?? 32, path.join(d, 'deck'), {}, 1, () => ({ ONLY: '75' })); if (quick) return quickly(d)
  for (const [k, cam, env] of P) { await several(`Where the water is, ${k}`, cam + ':0:1', [k], '.png', 1920, 8, path.join(d, 'sea'), { ...env, MASK: '1' }); await several(`Distances, ${k}`, cam + ':0:1', [k], '.png', 1920, 1, path.join(d, 'far'), { ...env, DEPTH: '1', DIM: '1', NEAR: k === 'rs' ? '28' : '50' }) }
  await maps('into', path.join(d, 'far'), path.join(d, 'depth')); into(d, 'plan', '.jpg'); move(path.join(d, 'deck', '075.jpg'), path.join(PUBLIC, 'plan/rs_deck.jpg')); into(path.join(d, 'depth', 'plan'), 'depth/plan', '.png'); P.forEach(([k], i) => move(path.join(d, 'sea', k + '.png'), path.join(PUBLIC, `sea/top/${n3(i)}.png`))); tidy(d); console.log('\n  In the site.')
}
async function sequence(s) {
  const [cam, n, near] = SEQ[s], d = path.join(Q.base, s), names = Array.from({ length: n }, (_, i) => n3(i)), all = `${cam}:0:${n}`, sharp = s === 'ring', META = { META: path.join(dir(d), 'meta.json') }
  await several(s, all, names, '.jpg', Q.w(sharp ? 2880 : 1920), Q.s ?? (sharp ? 24 : 48), path.join(d, 'jpg'), META); if (quick) return quickly(path.join(d, 'jpg'))
  if (s === 'arrive') await several('The opening picture, sharper', all, ['000'], '.jpg', 2880, 24, path.join(d, 'rest'), META)
  await several('Where the water is', all, names, '.png', 960, 8, path.join(d, 'sea'), { ...META, MASK: '1' }, 120)
  for (const [k, what] of [['1', 'seen through the glass'], ['2', 'to the glass itself']]) await several(`Distances, ${what}`, all, names, '.png', 1920, 1, path.join(d, 'far' + k), { ...META, DEPTH: k, NEAR: String(near) }, 120)
  await maps('turn', path.join(d, 'far1'), path.join(d, 'far2'), path.join(d, 'depth'), near)
  if (sharp) { await maps('size', path.join(d, 'jpg'), path.join(d, 'small'), 1920); into(path.join(d, 'jpg'), 'film/ring_rest', '.jpg'); into(path.join(d, 'small'), 'film/ring', '.jpg'); move(META.META, path.join(PUBLIC, 'film/meta.json')) } else into(path.join(d, 'jpg'), `film/${s}`, '.jpg')
  if (s === 'arrive') into(path.join(d, 'rest'), 'film/arrive_rest', '.jpg'); into(path.join(d, 'sea'), `sea/${s}`, '.png'); into(path.join(d, 'depth'), `depth/${s}`, '.png'); tidy(d); console.log(`\n  In the site: ${s}.`)
}
async function door() {
  const d = dir(path.join(Q.base, 'door')), list = path.join(d, 'cams.json'); fs.writeFileSync(list, execFileSync(process.execPath, [path.join(HERE, 'door_cams.mjs'), ROOT])); const n = JSON.parse(fs.readFileSync(list)).length, names = Array.from({ length: n }, (_, i) => n3(i)), env = { CAMLIST: list }, far = path.join(d, 'far', 'door')
  await several('The way into the lobby', `door:0:${n}`, names, '.jpg', Q.w(1920), Q.s ?? 48, path.join(d, 'jpg'), env); if (quick) return quickly(path.join(d, 'jpg'))
  await several('Distances', 'door:0:6', names.slice(0, 6), '.png', 1920, 1, far, { ...env, DEPTH: '1', NEAR: '12' }); await several('Distances, close by', `door:6:${n}`, names, '.png', 1920, 1, far, { ...env, DEPTH: '1', NEAR: '2' })   // the first six are there already
  await maps('into', path.join(d, 'far'), path.join(d, 'depth')); into(path.join(d, 'jpg'), 'film/door', '.jpg'); into(path.join(d, 'depth', 'door'), 'depth/door', '.png'); tidy(d); console.log('\n  In the site.')
}
async function cams() {   // where the camera stands in every picture: the water and the angles between two pictures are worked out from it
  const d = dir(path.join(NEW, 'cams')), out = {}, get = async (k, cam, env = {}) => { await shoot(`Cameras, ${k}`, cam, 960, 8, path.join(d, k + '_'), { CAMS: '1', META: path.join(d, 'meta.json'), ...env }); return JSON.parse(fs.readFileSync(path.join(d, k + '_cam.json'))) }
  for (const s in SEQ) out[s] = await get(s, `${SEQ[s][0]}:0:${SEQ[s][1]}`); out.top = [...await get('ph', 'top:0:1', { LIT: 'S' }), ...await get('pn', 'top:0:1', { LIT: 'N' }), ...await get('rs', 'topr:0:1')]
  fs.writeFileSync(path.join(PUBLIC, 'sea/cams.json'), JSON.stringify(out)); tidy(d); console.log('\n  In the site.')
}
const PIECE = { sf: 'sofa_s', gb: 'bed2', ch: 'tub', dc: 'dchair', wd: 'wardrobe', vn: 'vanity', st: 'stool', lamp: 'floorlamp' }, piece = n => { const p = PIECE[n.split('_')[0]]; return p ? `${n} (part of ${p})` : n }
async function check() {
  const old = rest[0] === 'all'; if (!old && !myHomes().some(h => h.furniture === 'mine')) stop('No home in my-homes.json has furniture of its own yet ("furniture": "mine").')
  console.log('  Measuring, half a minute'); let n = 0; await run('clash_check.py', 'room.blend', ['pano:0:0', 64, 1, 'none', .75], { CHECK: old ? 'all' : 'mine' }, l => {
    if (old) { if (l.startsWith('CL') && !l.startsWith('CL GEO')) console.log('  ' + l.slice(3)); return }
    const h = l.match(/^CL ==== (.*?) \d+ parts/), c = l.match(/^CL ([\d.]+) x\d+ +(\S+) \[.*?\] +in +(\S+) \[.*?\] +at \((.*?), (.*?), (.*?)\)/), t = l.match(/^CL TREE \S+ at \((.*?), (.*?)\) touches \d+ faces; best (\d+) with turn (\S+) and shift \((.*?), (.*?)\)/)
    if (h) console.log(`\n  ${h[1]}`); else if (c) { n++; console.log(`    ${piece(c[2])} cuts into ${piece(c[3])}, by up to ${Math.round(c[1] * 100)} cm, at x ${c[4]}, y ${c[5]}, ${c[6]} above the floor`) } else if (t) { n++; console.log(`    the tree at x ${t[1]}, y ${t[2]} touches something${+t[3] ? '' : `; it is free if you turn it by ${t[4]} and move it by ${t[5]}, ${t[6]}`}`) }
  }); if (!old) console.log(n ? '\n  Small numbers (1 to 3 cm) are often meant to be: a rug under a leg, a picture in a wall.' : '\n  Nothing cuts into anything.')
}

if (!JOBS[job]) {
  if (job) console.error(`\n  There is no job called "${job}".`)
  console.log('\n  npm run render -- <job>\n'); for (const [k, [text]] of Object.entries(JOBS)) console.log(`  ${k.padEnd(9)}${text.startsWith(k + ' ') ? text.slice(k.length + 1) : text}`)
  console.log('\n  --quick   small and grainy, in a fraction of the time. For a home they go into the site, everything else only into building/renders/quick\n')
} else (myHomes(), JOBS[job][1]()).catch(e => stop(e.message))
