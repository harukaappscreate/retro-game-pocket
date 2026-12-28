# The page

`docs/index.html` is one file. It asks no server for anything once it is loaded. It is built from this folder.

| File | What it does |
|---|---|
| `src/core.js` | The little 320 x 240 screen with 16 colours: title, drawing, tune, play. No browser in it, so it can be tested with Node |
| `src/app.js` | The board in 3D, its buttons, turning it over, taking it apart, the link that carries your hero and tune |
| `src/sound.js` | The notes. Sound is off until you turn it on |
| `src/text.js` | All words, English and Japanese, with a line about each part |
| `src/page.html` | Layout and colours |
| `src/data.json` | Pictures of both sides of the board and the places of its parts, made by `export.py` |
| `src/build.mjs`, `build.sh` | Put everything into `docs/index.html` |
| `export.py` | Reads `retro-game-pocket.kicad_pcb` (needs KiCad 7 or later with its Python, rsvg-convert, NumPy, OpenCV) |
| `gif.py` | Makes `images/play.gif` and `docs/card.png` (the picture shown with a link) from the page (needs Playwright, NumPy, Pillow, gifsicle) |

Build it: `./build.sh` (Node 20 or newer; it gets three.js 0.186.1 and esbuild from npm).

What is drawn from the design: the outline, the holes, the copper, the silkscreen, and where each part sits. What is only sketched: the bodies
of the parts, the screen module, the battery and the speaker. They are simple shapes with about the right size.

Without WebGL the page shows a flat picture of the board with ten buttons on it, and the programs work the same.
Your hero and tune stay in your browser (`localStorage`). They leave it only in a link you copy yourself.
