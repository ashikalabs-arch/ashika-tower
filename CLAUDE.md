# Ashika Tower

A website for a made-up pair of residential towers in Miami, and the Blender scripts that build them. Every view is a picture rendered in advance; the page plays the pictures and works out what lies between them. Given away free by Ashika Lab (@ashikalab). The person you are helping may never have built a website: explain in plain words, and do the terminal work for them.

## Run

- `npm install` once, then `npm run dev` (opens `http://localhost:5189`). `npm run build` writes `dist/`. Node 22.12 or newer. No framework: plain ES modules, three.js, Vite.
- `npm run render` lists the render jobs, `npm run render -- <job>` runs one. Needs Blender 5.1 or newer (found by itself, or its path in the variable `BLENDER`). `--quick` is small and grainy, for looking. One render at a time.
- The site needs no Blender. Only new pictures do.

## The most common request: add a home

489 homes, three of them and the lobby can be entered. `docs/ADD-A-HOME.md` has the whole way; in short:

1. The home's number is on its card in the site: `N.30.03` is north tower, floor 30, home 03. `S` is the south tower.
2. `npm run render -- look N.30.03` makes a small all-round picture per window in `building/renders`. **Look at them** and choose. Window 1 is the leftmost when you look out. It also prints where the walls stand at each window: most rooms get narrower towards the back, and some are open to the next one. The middle of each picture looks straight out of the window (`look` 0), a quarter of the width to the right is 90; it is taken 3 m from the glass.
3. Write the home into `my-homes.json` (the format is in the guide). `right`: metres from the middle of the window, -3 to 3. `back`: metres from the glass. `look`: degrees, 0 out of the window, 90 right, 180 into the room.
4. `npm run render -- home N.30.03 --quick`, look at `public/pano/N.30.03_<key>.jpg`, correct the point (not inside furniture, not closer than about .5 m to a wall) and run it again, because the site takes the point and the direction from the last render, not from `my-homes.json`. Then ask before the full one: 5 to 8 minutes a room on a MacBook with an M5 chip, more on others.
5. For furniture of its own: `"furniture": "mine"` in `my-homes.json`, then write it in `building/my_homes.py` after the example there. The way each piece faces and the materials are listed at the top of that file. Place it by the measures `look` printed, then run `npm run render -- check`: it measures whether a piece cuts into a wall, glass or another piece. Run it before showing a picture, and correct until nothing is left but 1 to 3 cm that are meant to be (a rug under a leg).

Do not promise the camera flight for such a home: it opens with a soft fade. The flights of the three ready homes are sequences of their own.

## Where things are

| What | Where |
|---|---|
| Headline and page structure | `index.html` |
| The whole behaviour: opening, turn, cards, flights, rooms | `src/main.js` (its first lines explain the order) |
| Angles between two pictures, from distance maps | `src/between.js` |
| The live waves | `src/sea.js` |
| Flying from the open plan into a room | `src/into.js` |
| The small floor plan on the cards | `src/homeplan.js` |
| The logo, letters drawn as lines | `src/name.js` |
| Type, colours, layout | `src/style.css` |
| Opening pictures of big files off the main thread | `src/unpack.js` |
| Pictures: opening, turn (`ring` 1920, `ring_rest` 2880 for when it stands still), flights | `public/film` |
| The open homes from above, and the points on them | `public/plan` |
| All-round pictures, 8192 x 4096, and where each one stands | `public/pano`, `public/pano/panos.json` |
| Masks of the water, and the cameras of all pictures | `public/sea`, `public/sea/cams.json` |
| Distance maps | `public/depth` |

The building, in `building/`:

| What | Where |
|---|---|
| Entry script: ground, shore, city, towers; it loads the others with `exec()` in one shared namespace | `build_tower.py` |
| Shapes, materials, lights: the helpers | `tower_lib.py`, `interior_lib.py` |
| The homes behind the windows, and which home is where | `tower_homes.py` |
| Penthouses, Bridge Residence, lobby, lift lobby | `penthouse.py`, `residence.py`, `residence_ends.py`, `lobby.py`, `lift_lobby.py` |
| Your homes | `my_homes.py`, and `my-homes.json` in the main folder |
| Every camera and every kind of render | `film.py` |
| Masks and maps from renders | `maps.py` |
| One command for all of it | `render.mjs` |
| Materials and far-away filling the scripts start from | `room.blend`, made by `build_room.py`; `textures/` |

## Rules that keep it working

- Units are metres. x is east (the ocean), y north, z up. A floor is 3.6 m, its rooms 3.24 m high.
- **Random numbers have an order.** The towers are filled from one random generator, so an extra call to `RF` or `random` in the middle changes every home after it, and then the pictures no longer match each other. Give new things their own `random.Random(n)`.
- A picture, its water mask, its distance map and its camera belong together. If the camera or the building changes, make all of them again: `render.mjs` does that for each job. If a camera move in `film.py` changes, run `cams` first.
- After a change of the building that is seen from outside, `ring`, `arrive`, `flights` and `above` all show the old one until they are rendered again. Say so before starting, with the time it takes (about 6 hours for everything on an M5).
- The page is judged by how it moves. Check in Safari as well as in Chrome: they open pictures very differently.
- The mouse only turns and looks. There is no walking through rooms.

## Common requests

- **Another name:** `<title>` and the texts in `index.html`, `logo('ASHIKA TOWER')` in `src/main.js` and the letters in `src/name.js` (only the letters of this name are drawn: use plain text or an SVG for another), the texts in `src/main.js`. The sign over the lobby is in `building/lobby.py` and in the pictures: `rooms lb_lobby`, then `door`. The Ashika name and symbol must go once the site is somebody's own.
- **Going online:** it is heavy (about 550 MB of pictures). Make smaller ones, connect the form (`$('#i-form').onsubmit` in `src/main.js`), then `npm run build`. It was made for computers; there is no phone version.
- **Lighter pictures:** keep file names and proportions. `public/film/ring_rest` may be 1920 wide too.

## Check your work

Open the page, scroll once, turn the towers both ways, open a card, enter Penthouse One, a room, and go back; then the Bridge Residence and the lobby. No errors in the console. `window.site` has the parts for testing (`site.mode`, `site.enter('PH')`).

## Licence

Free to use and change, also for clients. Not to be resold or passed on as a template. Details in `LICENSE.md`.
