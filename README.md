# Karlisle

A small online shop for a perfume brand that does not exist. Six perfumes from places and plants in the Philippines, in one simple glass bottle with a carved cap.

The brand, the bottles and the website were made from nothing for this portfolio. **Nothing here is for sale.**

## What you can do

- Look at the six perfumes, or start with a note you like
- See when to wear each perfume: the bottle is a sundial, and scrolling moves the sun
- Fill a bag, or take one small vial of each in the sample set. The bag is kept in your browser
- Make it a gift and write the card
- Check out with a test payment, which you can also let fail. Your name, email and address are checked but never saved
- Read three short stories, with their sources

What comes next is in [the blueprint](docs/BLUEPRINT.md).

## How it is made

| Part | With |
|---|---|
| Website | Next.js 16, React 19, TypeScript |
| Styles | Plain CSS, one file beside each part |
| Bag | Zustand, saved in the browser |
| Orders | Neon Postgres, Prisma |
| Pictures and logo | Rendered from our own 3D bottle with Blender's Python, see [`design/`](design/README.md) |

Every page except the order page is built ahead of time. Only paying and the order page need the database.

| Folder | Holds |
|---|---|
| `src/data` | Names, notes, prices and stories. Change the text here |
| `src/components` | The parts of a page. `home/` has the sections of the home page |
| `src/images`, `public/film` | The pictures and the sundial films, made by `design/siteimages.py` |
| `docs/brand/index.html` | The brand standard: logo, colors, type, spacing, photos and motion |
| `docs/mockup/home` | The mockups the website was built from |

## Run it

You need Node 20 or newer.

```bash
npm install
npx prisma generate
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000).

To place test orders, put a Postgres address in `.env` as `DATABASE_URL` and make the tables once in an empty database with `npx prisma db push`.

Before a pull request:

```bash
npm run lint
npm run typecheck
npm test
npm run build
```
