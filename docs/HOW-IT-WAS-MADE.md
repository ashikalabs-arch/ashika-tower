# How it was made

## The idea

A building that looks real, on a page that never makes you wait. A browser cannot draw this scene live: 27,539 objects, glass in front of glass, light bouncing in hundreds of rooms. So nothing of the building is drawn live. Every view was rendered in advance in Blender, and the page plays the pictures. What moves between them is worked out on the spot.

## What is in it

| | |
|---|---|
| Homes in the two towers | 489 |
| Objects in the scene | 27,539 |
| Pictures of the turn round the towers | 120 |
| Pictures of the opening | 72 |
| Pictures of the flights, and of the way into the lobby | 160 |
| Places to stand inside, each an all-round picture of 8192 x 4096 | 25 |
| Models, textures or photos taken from a library | 0 |

## The building is a script

There is no model that somebody pushed into shape by hand. `building/build_tower.py` writes the whole place from nothing in about 13 seconds: the floors, the terraces, the pools, the villas on the shore, the city across the bay. Claude Code wrote the scripts, we looked at the pictures and said what was wrong. Many times.

**It was planned from the inside.** Before the facade there was a floor plan: a core with the lifts, a corridor, several homes on a floor, a front door for each, a lobby that you reach from the road. A building that works inside looks right from outside, because the windows are where rooms are.

**No two homes in a row are alike.** Behind the windows there are three room layouts, ten kinds of back wall, many sets of furniture, four colours of light, and some homes where nobody is in. The script compares each home with its neighbours and with the ones above and below, and picks the one that repeats least. That is what keeps two towers from looking like a pattern.

**Dusk.** We tried a sunset and went back. At dusk the sky is still bright enough to show the shape, and dark enough for the windows to glow.

## The page

**The turn.** 120 pictures, three degrees apart, is not enough for a smooth turn. So for every picture there is also a map of how far everything in it is (`public/depth`). With it the page works out each angle between two pictures while you drag (`src/between.js`). The flights work the same way.

**The water.** A still sea gives a picture away at once. A mask for every picture says where the water is (`public/sea`), and the waves are drawn live on top, in the right perspective, because the page knows where the camera stood (`src/sea.js`).

**Every home lights up.** Under the pictures there is a very simple 3D model of the towers that you never see. It is there for the mouse: it knows which home you point at, on every angle.

**Into a room without a cut.** From the open plan, seen from above, the camera flies down into the room. The plan and the room are two different pictures. Both have a map of distances, so for a second the page can build a rough space out of each and move through it (`src/into.js`).

## What we would tell ourselves at the start

1. **Look at small pictures early.** Most mistakes were visible in a picture that took twenty seconds. The big ones only made them sharper.
2. **Render only what shows the change.** The first plan came to 25 hours of rendering. In the end everything together is about six.
3. **Let a script look for the mistakes a picture hides.** `npm run render -- check` measures whether a piece of furniture cuts into a wall, a window or another piece. It found things we had looked straight at and missed.
4. **Leave out the clever part.** An animated drawing, a build-up, an elaborate change between scenes: we made them and threw them away. The towers in their best view, from the first second, was better than all of it.
5. **Check in the browser people use.** Something that was smooth in Chrome stuttered in Safari, and the reason was how each of them opens a picture.
