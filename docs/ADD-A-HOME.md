# Add a home

489 homes stand in the two towers, and every one of them has rooms, simple furniture, a terrace and a real view. Three can be entered as the project comes: Penthouse One, Penthouse Two and the Bridge Residence, and the lobby. This page shows how to open any other one.

You need [Blender](https://www.blender.org/download/) 5.1 or newer. It is free. You never have to open it yourself: one command does the work. A computer with a good graphics chip makes it quick; without one it works, but many times slower.

![A home added this way: its card in the towers, and its living room](my-home.jpg)

## 1. Choose the home

Run the site (`npm run dev`) and click a home in the towers. Its number stands on the card, for example **N.30.03**: the north tower, floor 30, home 03.

The site keeps this terminal busy. Leave it running, and open a second terminal in the same folder for the commands below.

## 2. Look out of its windows

```bash
npm run render -- look N.30.03
```

After a minute or two there is one small all-round picture for every window of the home in `building/renders`, called `look_N.30.03_window-1.jpg`, `window-2` and so on. Window 1 is the leftmost when you stand inside and look out. Behind most windows there is a room of its own, about 6 metres wide and 6 metres deep; some stand open to the one beside them. Choose the ones you like. Now and then the curtains of a window are nearly closed: take another one there.

Each picture is taken 3 metres from the glass. Its middle looks straight out of the window, and its left and right edges look back into the room.

The command also prints how much room there is at every window: where the side walls and the back wall stand. The towers are ovals, so most rooms get narrower towards the back.

## 3. Write it down

Open `my-homes.json`, in the main folder. It is empty when you get it. Put your home in it:

```json
{
  "homes": [
    {
      "home": "N.30.03",
      "name": "The Park Home",
      "rooms": [
        { "key": "living",  "title": "Living",  "window": 2, "right": 0, "back": 3, "look": 0 },
        { "key": "bedroom", "title": "Bedroom", "window": 1, "right": 0, "back": 2, "look": 180 }
      ]
    }
  ]
}
```

| | |
|---|---|
| `home` | The number on the card |
| `name` | What the site calls it. Leave it out and the site shows the number |
| `key` | A short name for the room, small letters without spaces. The picture file is named after it |
| `title` | What the visitor reads |
| `window` | Which window you stand at |
| `right` | How many metres to the right of the middle of that window: -3 to 3 |
| `back` | How many metres from the glass: .5 is right at it, 5 is near the back wall |
| `look` | Where the visitor looks first: 0 straight out of the window, 90 to the right, 180 into the room, 270 to the left. In the pictures of step 2: the middle is 0, a quarter of the width to the right is 90 |

The first room in the list is the one that opens first. Another home goes after the first one, with a comma between them.

## 4. Render it

First a quick one, to see that you stand in the right place. A minute or two:

```bash
npm run render -- home N.30.03 --quick
```

Refresh the page, find the home in the towers and click it. The towers fade into the room; the other rooms are the buttons at the bottom right.

Standing inside a table, or looking the wrong way? Change `right`, `back` or `look`, and run the same line again: a change in the file is seen only after that. When it is right, make it in full:

```bash
npm run render -- home N.30.03
```

That is 5 to 8 minutes a room on a MacBook with an M5 chip. You can stop it with `Ctrl + C`; run the same line again and it goes on from the rooms that are done. To make only one room, add its key: `home N.30.03 living`.

## Your own furniture

The furniture that is there is simple: it was made to be seen through a window from outside. To furnish a home properly, add one line to it in `my-homes.json`:

```json
"furniture": "mine"
```

Now the home is empty: walls, glass, columns and terrace. What stands in it is written in `building/my_homes.py`. There is a finished example in it, a living room and a bedroom for N.30.03 (the ones in the picture above), which you can copy and change. The pieces made for the penthouses are all there to use: the sofa, the armchair, the bed, the olive tree, the lamps, the books. The top of the file lists every piece, how big it is, which way it faces, and every material.

When you have placed the furniture, let the computer measure it:

```bash
npm run render -- check
```

It finds what a picture hides: a sofa that goes into a wall, a plant in a window. It tells you which piece, where, and into what. One to three centimetres are often meant to be, such as a rug under a leg.

This is the part where Claude Code helps most. Open the folder in it and ask, for example:

> Add home S.22.05 with a living room and a bedroom, with my own furniture. Make it calm and light: oak, linen, one green armchair. Show me quick pictures first.

## A picture made somewhere else

A room can also be any 360 degree picture: from another 3D program, or a photo from a 360 camera. It has to be twice as wide as it is high (8192 x 4096 is what the site uses), a `.jpg`.

1. Save it as `public/pano/N.30.03_living.jpg`: the number of the home, a line, the key of the room.
2. Write the room without a `window`: `{ "key": "living", "title": "Living", "look": 0 }`. Here `look` counts from the middle of the picture.

No rendering, and no Blender.

## Good to know

- **The way in is a soft fade.** The three homes that are ready have a flight of the camera: up the tower, over it, and down into the room. Those are more than 140 pictures, made for those homes only.
- **The plan on the card is a typical plan.** It shows how a home of that size would be laid out. Behind the windows the rooms are simpler, one behind each window, without kitchens and bathrooms of their own.
- **From outside, the towers still show the old furniture** behind the windows of your home. It can hardly be seen. If you want it right, `npm run render -- ring` makes the 120 pictures of the turn again: about an hour and a half, or more on another computer.
- **A home like the penthouses** is a bigger job: `building/penthouse.py` is more than 300 long lines of furniture, and it took many rounds of looking and correcting.

## If something goes wrong

| What you see | What to do |
|---|---|
| `Blender was not found` | Install it from [blender.org](https://www.blender.org/download/). If it is in an unusual place, put its full path in an environment variable called `BLENDER` |
| `There is no home ...` | Take the number from the card in the site. The floors of the sky club, the gym and the lobby have no homes |
| `NO SUCH WINDOW` | The home has fewer windows than that. `look` shows how many |
| The card says `Its picture is not there yet` | Run the line it shows, then refresh the page |
| The page is white or shows an error about `my-homes.json` | A comma or a bracket is missing or too many. `npm run render -- home` and the number of your home tells you the line |
| Your home does not say `Select to enter.` | Its number in `my-homes.json` is not the one on the card, or the file was not saved |
| A faint upright line on one wall | Only quick pictures have it, where their two edges meet. It is gone in the full one |
| `RENDERS ON the processor` | Blender found no graphics chip it can use. It still works. Use `--quick` first, and leave the full one for the night |
| Anything else | The whole report is in `building/renders/log.txt`. Claude Code can read it for you |
