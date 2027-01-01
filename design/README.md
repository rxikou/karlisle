# Karlisle design source

Everything that makes the logo and pictures. The finished files are in `docs/brand` and `docs/mockup/home`.

| File | Makes |
|---|---|
| `logo.py` | The vector logos in `docs/brand/logo/final` |
| `logooptions.py` | Five improved logos to choose from, in `docs/brand/logo/options` |
| `logoprint.py` | Those logos on a bag, box, wrapped box and card |
| `logopage.py` | `docs/brand/logo-options.html`, the page to choose from |
| `logotype.py` | New lettering for the logo, with the old stamp, in `docs/brand/logo/lettering` |
| `letterpage.py` | `docs/brand/logo-lettering.html`, the page to choose the lettering from |
| `parts.py` | The banner, header, menu and footer on every page. Styles are in `docs/mockup/home/parts.css` |
| `framepage.py` | The four sets they were chosen from, `home-frame.html` and `frame-options.html`. Kept to look back at; it no longer runs |
| `waves.py` | The wave pattern for the cap, box, label and paper |
| `labels.py` | The ink colours, the label's size and the earlier round stamps |
| `halflabel.py` | The label: a two-colour pattern on top, the name and Karlisle below |
| `bottle.py` | The bottle, box and vial renders. Names, notes and liquid colours are in `PERFUMES` and `LIQUID` |
| `assets.py` | Downloads the free scans (lime, bark, stones, leather, skies) into `assets/`. They come from Poly Haven, licence CC0 |
| `splash.py` | The water splashes in the Dalayap pictures |
| `scenes.py` | Each perfume photographed with what it is made of, four angles each |
| `buttonwaves.py` | The carved cap inside the buttons |
| `brandpage.py` | The brand standard, `docs/brand/index.html` |
| `hoverwaves.py` | The carved waves inside the buttons. The other hover details are in `docs/mockup/home/hover.css` |
| `studio.py` | The plain studio set: four shots of each bottle without props, and the six in one line |
| `gallery.py` | `docs/brand/gallery.html`, the page to choose those pictures from |
| `pictures.py` | The web pictures, cut and compressed from the renders |
| `homepage.py` | `docs/mockup/home/index.html`, the first home page mockup |
| `perfumepage.py` | The six perfume pages, `docs/mockup/home/perfume-*.html`. It also runs `layouts.py` |
| `motion.py` | The chosen scroll effects, put into the home page by `layouts.py`. Styles are in `docs/mockup/home/motion.css`, behaviour in `motion.js` |
| `scrollpage.py` | The page they were chosen from, `home-scroll.html`. Kept to look back at; it no longer runs |
| `buypages.py` | The mockups of the sample set, checkout and order page, `docs/mockup/home/sample-set.html`, `checkout.html` and `order.html`. The bag in them is `buy-bag.js` |
| `notesfilm.py` | The sundial films on the perfume pages, one picture of 2688 by 1408 for every 7.5 minutes. About 10 minutes per perfume, with Blender's Python: `python notesfilm.py 160 32 elemi`, then `python siteimages.py film`, which only converts pictures that are new. To draw a film again, delete its pictures in `build/film/hd` first |
| `siteimages.py` | The pictures of the real website, in `src/images`. Run it after new renders: `python siteimages.py` |
| `readme.html` | The pictures of the README and the cover for shared links, in `docs/readme`. The sundial film there is a recording of the Ilocos page |
| `layouts.py` | The layout proposals A to F and the page that compares them, `docs/mockup/home/layouts.html` |

`docs/brand/index.html` is written by `brandpage.py`; change the text there.

## Setup

Python 3.13. Rendering uses an NVIDIA graphics card when there is one.

```bash
pip install bpy==5.3.1 numpy scipy pillow fonttools skia-pathops uharfbuzz
python waves.py
python labels.py
python halflabel.py
```

## The label

The bottle uses the half-pattern label in two colours. `halflabel.py` draws it, in one and two colours, for all six perfumes:

```bash
python halflabel.py          # all six; add numbers for only some, like: python halflabel.py 0 3
```

To see the labels on the bottles for `docs/brand/labels.html`, use Blender's Python:

```bash
FINAL=1 python labelset.py 100 170 two one
```

`labelset.py art` draws the earlier designs 4, 5 and 6. To change which label every picture uses, edit `LABEL` in `bottle.py`.

## The cap

The cap is nearly black. Its colour is `metal()` and `DEEP` in `bottle.py`, used by every picture. On white paper it also needs `dark()`, a dark card for it to reflect.

## Photo edges

On the website a photo has either a clear frame or none at all. Plain photos that almost match the page look like a mistake, so `pictures.py` levels their background (`level`) and `layouts.css` fades them into the page, or they get a deeper backdrop.

## The photo gallery

1. `python assets.py` downloads the scans, once.
2. `splash.py` needs the full Blender 4.5 program, because the water simulator in the Python package is broken. The commands are at the top of the file. Copy the frame you like to `build/splash-crown-use.npz` and `build/splash-side-use.npz`.
3. Make the pictures with `real.py`, see below.
4. `python gallery.py` converts the pictures and writes the page.

## Changing a perfume's name or colour

1. Edit `PERFUMES` and `LIQUID` in `bottle.py`, the ink in `labels.py`, the pattern and second colour in `halflabel.py`, the name in `labelset.py`, the slugs in `pictures.py` and the text in `homepage.py`.
2. Try it small and quick: `python bottle.py 30 130 sun-0`
3. Render everything, about 20 minutes: `bash render-all.sh`
4. `python pictures.py hero sun rest layouts photos studio perfume brand`, `python homepage.py` and `python perfumepage.py`

Renders go to `build/`, which git ignores. The font is Jost, under the SIL Open Font License.

## More realistic scenes

The gallery uses these. `photos.py` cuts real leaves, petals, fruit and skin out of CC0 photos (iNaturalist, and rawpixel for the cut lime). `real.py` uses them with scanned tables, window light, small flaws and a camera finish. `scenes.py` still holds the shared parts and the first versions. `ripples.py` grows the wind ripples for the Ilocos dunes, which are built at their real size (1 unit is about 7 cm) with haze and blowing sand. `compare.py` writes a before and after page, `docs/brand/realism.html`.

```sh
python assets.py; python photos.py; python ripples.py   # once
python real.py 45 32 ylang-d                # small test, about 20 seconds
FINAL=1 python real.py 100 180 ylang-d      # full picture, about 3 minutes
python gallery.py

FINAL=1 python studio.py 100 150 ylang-e    # studio photo, about 1 minute
```
