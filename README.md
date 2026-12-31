# Karlisle

A small online shop for a perfume brand that does not exist. Six perfumes from places and plants in the Philippines, in one simple glass bottle with a carved cap.

The brand, the bottles and the website were made from nothing for this portfolio. **Nothing here is for sale.**

## What you can do

- Look at the six perfumes, or start with a note you like
- Read how each perfume changes as you wear it
- Fill a bag and make it a gift. The bag is kept in your browser
- Read three short stories, with their sources

Checkout is not open yet. It comes next, see [the blueprint](docs/BLUEPRINT.md).

## How it is made

| Part | With |
|---|---|
| Website | Next.js 16, React 19, TypeScript |
| Styles | Plain CSS, one file beside each part |
| Bag | Zustand, saved in the browser |
| Orders, not in use yet | Neon Postgres, Prisma |
| Pictures and logo | Rendered from our own 3D bottle with Blender's Python, see [`design/`](design/README.md) |

Every page is built ahead of time and works without the database.

| Folder | Holds |
|---|---|
| `src/data` | Names, notes, prices and stories. Change the text here |
| `src/components` | The parts of a page. `home/` has the sections of the home page |
| `src/images` | The pictures, made by `design/siteimages.py` |
| `docs/brand/index.html` | The brand standard: logo, colors, type, spacing, photos and motion |
| `docs/mockup/home` | The mockups the website was built from |

## Run it

You need Node 20 or newer.

```bash
npm install
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000).

Before a pull request:

```bash
npm run lint
npm run typecheck
npm test
npm run build
```
