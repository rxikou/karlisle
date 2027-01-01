<a href="https://karlisle.vercel.app"><img src="docs/readme/hero-screens.webp" alt="The Karlisle home page on a computer and a perfume page on a phone" width="100%"></a>

# Karlisle

**The perfume that tells you when to wear it.**

Karlisle is a concept perfume brand, inspired by my love for perfumes. Its six scents come from places and plants in the Philippines, from tobacco leaf in Ilocos to warm rain on Burgos St. They share one simple glass bottle with a carved black cap. In the shop, that bottle is a sundial, and its shadow points at the best hour to put the perfume on.

**[Visit the shop](https://karlisle.vercel.app)** · [See the brand](https://rxikou.github.io/karlisle/docs/brand/) · [Get in touch](#want-a-shop-like-this)

## One wave, everywhere

Karlisle has one sign, an irregular wave. It is in the logo, carved into the cap, printed on the labels and pressed into the wrapping paper. On the website it rises out of the page under your pointer. Color comes only from the perfume in the bottle.

<img src="docs/readme/wave.webp" alt="The same wave in the logo, the cap, the label, the wrapping and the website" width="100%">

## A perfume with its own hour

Most perfume shops give you a list of notes. Karlisle also gives you a time of day. Scroll, and the sun moves over the bottle until its shadow reaches the right hour. Keep going, and the notes change as the hours pass.

<a href="https://karlisle.vercel.app/perfumes/ilocos#when"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/sundial-still.webp"><img src="docs/readme/sundial.webp" alt="The Ilocos page through one day: the bottle's shadow turns from morning to night, and at 5:30 PM the page says Put it on now" width="100%"></picture></a>

| A visitor can | How |
|---|---|
| **Find a perfume** | Pick a name, or start with a note they like |
| **Know when to wear it** | The sundial compares its best hour with the time where they are |
| **Try before buying** | One small vial of all six in the sample set |
| **Give it to someone** | Wrapping, and a card that shows their words while they type |
| **Buy without an account** | One checkout page. Payment is in test mode, so nothing is charged |

<img src="docs/readme/phones.webp" alt="Four phone screens: the home page, the sundial, a gift message in the bag, and checkout" width="100%">

## The result

Home page of the live site, measured with Lighthouse 12 on January 1, 2027:

| | Computer | Phone |
|---|:-:|:-:|
| **Speed** | 100 | 96 |
| **Accessibility** | 96 | 96 |
| **Best practices** | 100 | 100 |
| **Search engines** | 100 | 100 |
| **Main content visible after** | 0.7 s | 2.7 s |

Every purchase step also works with the keyboard alone, and people who ask their device for less motion get still pictures.

## What could change for your shop

- **Names, prices, notes and stories** are in one folder, [`src/data`](src/data)
- **Payment** is one small file, [`payment.ts`](src/lib/payment.ts). A real provider can take its place
- **Pictures** are drawn from one 3D bottle, so a new label or color does not need a photo shoot

## Want a shop like this?

Tell me what you sell and what your shop needs.

**[tech.seanekarl@gmail.com](mailto:tech.seanekarl@gmail.com)** · [LinkedIn](https://www.linkedin.com/in/seane-garcia/)

## Under the hood

| Part | Made with |
|---|---|
| Website | Next.js 16, React 19, TypeScript, plain CSS |
| Orders | Neon Postgres, Prisma |
| Pictures and logo | Blender and Python, see [`design/`](design/README.md) |
| Online | Vercel, with tests on every push to `main` |

<details>
<summary><b>Run it on your computer</b></summary>

You need Node 20 or newer.

```bash
npm install
npx prisma generate
npm run dev
```

Then open [localhost:3000](http://localhost:3000). Everything except paying works without a database.

To place test orders, put a Postgres address in `.env` as `DATABASE_URL`, then make the tables once in an empty database with `npx prisma db push`.

Before a pull request: `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`.
</details>

<img src="docs/readme/foot.webp" alt="The carved wave of the cap, up close" width="100%">
