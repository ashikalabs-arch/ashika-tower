# Ashika Tower: two towers you can turn, light up and walk into

**[Download the project (ZIP)](https://github.com/ashikalabs-arch/ashika-tower/releases/latest/download/ashika-tower.zip)** · **[How to open it](#how-to-download-and-open-it)** · **[Add a home](docs/ADD-A-HOME.md)** · **[How it was made](docs/HOW-IT-WAS-MADE.md)**

![Two towers on the shore of Miami at dusk](docs/cover.jpg)

This is the whole project behind the Reel: the website, every picture in it, and the scripts that build the towers in Blender. It's free. Take it apart, change it, build your own.

Made by [Ashika Lab](https://www.instagram.com/ashikalab/), a design studio for immersive websites.

![Penthouse One from above, its living room, the Bridge Residence, the lobby](docs/inside.jpg)

## What is in it

- **The website.** Turn the towers all the way round. Every one of the 489 homes lights up under the mouse and shows its card and its floor plan.
- **Three homes and the lobby that you can enter:** Penthouse One, Penthouse Two, the Bridge Residence. 25 places to stand, and from each one you look all the way round.
- **The building itself:** the scripts that write the towers, the furniture and the shoreline in Blender, and one command that renders any picture again.

**Only those three homes and the lobby are ready to enter.** The other homes show their card, not their rooms. All of them do have rooms and a view, and you can open any of them yourself: [Add a home](docs/ADD-A-HOME.md) shows how, step by step.

## How to download and open it

You need a computer, about 1.5 GB of free space, and no GitHub account.

1. **[Download the project (ZIP)](https://github.com/ashikalabs-arch/ashika-tower/releases/latest/download/ashika-tower.zip)**, about 550 MB. When it's done, double-click the file to unzip it (on Windows: right-click, *Extract All*).
2. **Install Node.js**, the free program that runs the site on your computer: [nodejs.org](https://nodejs.org), the version marked LTS, and click through the installer.
3. **Open a terminal in the unzipped folder** (`ashika-tower`). On a Mac: right-click the folder, then *Services*, *New Terminal at Folder*. On Windows: open the folder, right-click an empty spot, then *Open in Terminal*.
4. Type these two lines, pressing Enter after each:

```bash
npm install
```

```bash
npm run dev
```

The site opens in your browser at `http://localhost:5189`. Drag the towers to turn them, and choose a home.

To stop it, press `Ctrl + C` in the terminal.

You do **not** need Blender for this. You need it only to make new pictures.

## Make it yours

**With Claude Code (the easy way).** Open the folder in [Claude Code](https://claude.com/claude-code) and just ask. The file `CLAUDE.md` already explains the project to it. For example:

> Rename the project to Marea Residences: the logo, the title of the page and the texts.

> Add home N.30.03 with a living room and a bedroom.

> Change the headline, and connect the form to my email service.

**By hand.**

| What | Where |
|---|---|
| The headline | `index.html` |
| How fast everything moves | `MS` at the top of `src/main.js` |
| The texts on the cards and the list of amenities | `src/main.js` |
| Colours and type | the first lines of `src/style.css` |
| The logo | `src/name.js`, letters drawn as lines. It has only the letters of ASHIKA TOWER, so for another name put your own SVG or plain text instead |
| The name over the lobby door | part of the picture. Change it in `building/lobby.py`, then `npm run render -- rooms lb_lobby` and `npm run render -- door` |
| Homes that can be entered | `my-homes.json` |

**The pictures.** `npm run render` lists every job there is. `npm run render -- test` makes one small picture, to see that Blender works on your computer.

## Before you put it online

- **It is heavy.** It was made for a large screen and for filming, with about 500 MB of pictures. Visitors load only what they look at, but the turn round the towers alone is about 75 MB, and three times that once every angle has been looked at standing still. For a public site make smaller pictures first.
- **It was made for a computer.** We did not build a version for phones.
- The form sends nothing. The place to connect it is `$('#i-form').onsubmit` in `src/main.js`.
- Ashika Tower does not exist. Replace the name, the numbers and the texts, and do not use these pictures to offer a real property.
- `npm run build` makes a `dist` folder. That folder is the finished site, ready for any static host.

## What we tested

The site: on a Mac, in Safari's engine and in Chrome. The rendering: on a Mac with an Apple chip and Blender 5.1. The render command is written for Windows and Linux and for other graphics chips too, but we have not tried it there. If something breaks, tell us.

## What it is built with

[Blender](https://www.blender.org) (Cycles) with Python scripts, [three.js](https://threejs.org) and [Vite](https://vite.dev), built with Claude Code.

## Using it

Free to learn from, change and use, for yourself or for a client. Please don't resell it or pass it on as a template. The details are in [`LICENSE.md`](LICENSE.md).

Built something with it? Send it to [@ashikalab](https://www.instagram.com/ashikalab/). We want to see it.
